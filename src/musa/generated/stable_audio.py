"""Pinned Stable Audio 3 Medium adapter. Imports the isolated runtime lazily."""
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess

from musa.retrieval.contracts.artifacts import configuration_hash, file_hash
from .models import Generator
from .runner import object_file

SOURCE_REVISION = '790793b89ddceea612be9ce42ff6830d18f6fa57'
MODEL_REVISION = 'd4d3579395a8ac0df4ab13b5b1d7138ce7290f81'
MODEL_ID = 'stabilityai/stable-audio-3-medium'
FLASH_VERSION = '2.8.3'
CONTROLS = dict(steps=8, batch_size=1, cfg_scale=1.0, duration=10,
                chunked_decode=True, truncate_output_to_duration=True)


def verify_snapshot(snapshot: Path):
    """Verify published LFS SHA-256 / Git blob identities, not a directory name."""
    import hashlib
    pin = json.loads((Path(__file__).resolve().parents[3] /
                      'requirements/generation-snapshot.json').read_bytes())
    if (pin['repository'], pin['revision']) != (MODEL_ID, MODEL_REVISION):
        raise ValueError('snapshot pin identity mismatch')
    hashes = {}
    for entry in pin['files']:
        path = snapshot / entry['rfilename']
        if not path.is_file() or path.stat().st_size != entry['size']:
            raise ValueError(f"missing/wrong-size pinned snapshot file: {entry['rfilename']}")
        sha = file_hash(path)
        if 'lfs' in entry:
            valid = sha == entry['lfs']['sha256']
        else:
            data = path.read_bytes()
            valid = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() == entry['blobId']
        if not valid:
            raise ValueError(f"snapshot hash mismatch: {entry['rfilename']}")
        hashes[entry['rfilename']] = sha
    return hashes


def prepare(root: Path, snapshot: Path):
    """Preflight local pinned snapshot and runtime; no generation or ledger mutation.

    Snapshot must be downloaded with snapshot_download(MODEL_ID, revision=MODEL_REVISION).
    All constituent files are hashed, including the bundled text encoder/tokenizer.
    """
    import torch
    from flash_attn import flash_attn_func
    if platform.python_version_tuple()[:2] != ('3', '12'):
        raise RuntimeError('generation requires the isolated Python 3.12 runtime')
    distribution = importlib.metadata.distribution('stable-audio-3')
    direct = json.loads(distribution.read_text('direct_url.json') or '{}')
    if direct.get('vcs_info', {}).get('commit_id') != SOURCE_REVISION:
        raise RuntimeError('stable-audio-3 source revision mismatch')
    if torch.__version__ != '2.7.1+cu126' or importlib.metadata.version('flash-attn').split('+')[0] != FLASH_VERSION:
        raise RuntimeError('torch/Flash Attention version mismatch')
    if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
        raise RuntimeError('expose exactly one A6000 with CUDA_VISIBLE_DEVICES')
    if 'A6000' not in torch.cuda.get_device_name(0):
        raise RuntimeError('expected an NVIDIA RTX A6000')
    # Exercise an actual FA2 kernel before loading the model.
    q = torch.randn(1, 32, 2, 64, device='cuda', dtype=torch.float16)
    flash_attn_func(q, q, q)
    torch.cuda.synchronize()
    snapshot = snapshot.resolve()
    if snapshot.name != MODEL_REVISION:
        raise ValueError('expected a Hugging Face snapshot at the pinned revision')
    hashes = verify_snapshot(snapshot)
    environment = dict(python=platform.python_version(), platform=platform.platform(),
        packages=dict(sorted((d.metadata['Name'], d.version) for d in importlib.metadata.distributions())),
        source_revision=SOURCE_REVISION, checkpoint_revision=MODEL_REVISION, snapshot_files=hashes,
        driver=subprocess.check_output(['nvidia-smi', '--query-gpu=name,uuid,driver_version',
                                        '--format=csv,noheader'], text=True).strip(),
        cuda_runtime=torch.version.cuda, device=torch.cuda.get_device_name(0),
        visible_device_uuid=str(torch.cuda.get_device_properties(0).uuid))
    ref = object_file(root, json.dumps(environment, sort_keys=True).encode(), '.json')
    implementation = {name: file_hash(Path(__file__).with_name(name))
                      for name in ('runner.py', 'stable_audio.py', 'models.py', 'artifacts.py')}
    config = dict(implementation_sha256=implementation,
                  source_revision=SOURCE_REVISION, checkpoint_revision=MODEL_REVISION,
                  snapshot_files=hashes, controls=CONTROLS, model_half=True,
                  wav_subtype='FLOAT', prompt_template_version='musa-single-part-1')
    return Generator(identifier=MODEL_ID, revision=MODEL_REVISION,
        checkpoint_sha256=hashes['model.safetensors'],
        license_reference=f'https://huggingface.co/{MODEL_ID}/blob/{MODEL_REVISION}/LICENSE.md (plus LICENSE_GEMMA.md)',
        environment=ref, configuration=config, configuration_sha256=configuration_hash(config),
        device='cuda:0 NVIDIA RTX A6000')


class StableAudio:
    def __init__(self, snapshot, observation_root=None):
        self.snapshot = Path(snapshot)
        self.observation_root = observation_root
        self.model = None
        self.observations = []

    def __call__(self, request):
        import time
        import torch
        from stable_audio_3 import StableAudioModel
        from stable_audio_3.loading_utils import load_diffusion_cond
        if self.model is None:
            config = json.loads((self.snapshot / 'model_config.json').read_bytes())
            # Resolve the bundled encoder locally, never a floating remote revision.
            def localize(value):
                if isinstance(value, dict):
                    if value.get('type') == 't5gemma':
                        value['config']['model_path'] = str(self.snapshot / 't5gemma-b-b-ul2')
                        value['config'].pop('repo_id', None)
                        value['config'].pop('subfolder', None)
                    if value.get('model_name') == 'google/t5gemma-b-b-ul2':
                        value['model_path'] = str(self.snapshot / 't5gemma-b-b-ul2')
                        value.pop('repo_id', None)
                        value.pop('subfolder', None)
                    for child in value.values():
                        localize(child)
                elif isinstance(value, list):
                    for child in value:
                        localize(child)
            localize(config)
            model = load_diffusion_cond(config, str(self.snapshot / 'model.safetensors'), device='cuda:0', model_half=True)
            self.model = StableAudioModel(model, config, 'cuda:0', True)
        torch.cuda.reset_peak_memory_stats()
        start = time.perf_counter()
        result = self.model.generate(prompt=request.prompt, seed=request.seed, **CONTROLS)
        torch.cuda.synchronize()
        if result.ndim != 3 or result.shape[0] != 1:
            raise ValueError('unexpected upstream audio shape')
        pcm = result[0].detach().cpu().float().numpy().T.copy()
        self.observations.append(dict(attempt_id=request.attempt_id,
            seconds=time.perf_counter()-start, peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            peak_reserved_bytes=torch.cuda.max_memory_reserved(), frames=pcm.shape[0],
            sample_rate=self.model.model.sample_rate))
        if self.observation_root is not None:
            object_file(self.observation_root, json.dumps(self.observations[-1], sort_keys=True).encode(), '.json')
        return pcm, self.model.model.sample_rate
