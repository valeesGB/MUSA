"""Local model adapters for the RM-005 follow-up."""

from contextlib import contextmanager
import csv
import importlib.metadata
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from musa.retrieval.contracts.artifacts import file_hash
from scripts.evaluate_instrument_alternatives import PINS, TAG_INDICES


def waveform(data, rate):
    import librosa
    import soundfile as sf

    pcm, original_rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    return librosa.resample(pcm.mean(axis=1), orig_sr=original_rate, target_sr=rate)


def cosine(audio, text):
    def normalized(vectors):
        matrix = np.stack(vectors).astype(np.float64)
        norm = np.linalg.norm(matrix, axis=1, keepdims=True)
        if not np.isfinite(norm).all() or np.any(norm == 0):
            raise ValueError("invalid embedding norms")
        return matrix / norm

    return normalized(audio) @ normalized(text).T


def check_assets(method, assets):
    pins = json.loads(PINS.read_bytes())[method]
    for package, version in pins["packages"].items():
        if importlib.metadata.version(package) != version:
            raise ValueError(f"{package} must be {version}")
    for name, expected in pins["files"].items():
        if file_hash(assets / name) != expected:
            raise ValueError(f"model file hash mismatch: {name}")
    for name, revision in pins.get("git", {}).items():
        source = assets / name
        head = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
        dirty = subprocess.check_output(
            ["git", "-C", source, "status", "--porcelain", "--untracked-files=no"], text=True
        )
        if head != revision or dirty:
            raise ValueError(f"expected pristine {name} source at {revision}")


def panns(assets, torch):
    labels_path = assets / "panns/class_labels_indices.csv"
    # panns-inference consults this path as soon as the package is imported.
    default_labels = Path.home() / "panns_data/class_labels_indices.csv"
    if file_hash(default_labels) != file_hash(labels_path):
        raise ValueError("PANNs runtime label CSV differs from the pinned CSV")
    from panns_inference.models import Cnn14

    with labels_path.open(newline="") as stream:
        names = {int(row["index"]): row["display_name"] for row in csv.DictReader(stream)}
    if {index: names[index] for index in TAG_INDICES.values()} != {
        142: "Bass guitar", 143: "Acoustic guitar", 153: "Piano", 162: "Drum kit",
    }:
        raise ValueError("PANNs AudioSet class mapping mismatch")
    model = Cnn14(sample_rate=32000, window_size=1024, hop_size=320,
                  mel_bins=64, fmin=50, fmax=14000, classes_num=len(names))
    checkpoint = torch.load(assets / "panns/Cnn14.pth", map_location="cpu", weights_only=True)
    model.load_state_dict(checkpoint["model"])
    model.cuda().eval()

    def score(audio, queries):
        columns = [TAG_INDICES[query_id] for query_id, _ in queries]
        scores = []
        for data in audio:
            sample = torch.from_numpy(waveform(data, 32000)).unsqueeze(0).cuda()
            scores.append(model(sample, None)["clipwise_output"][0, columns].cpu().numpy())
        return np.stack(scores)

    return score


def mulan(assets, torch):
    sys.path.insert(0, str(assets / "muq/src"))
    from muq import MuQMuLan

    config = json.loads((assets / "mulan/config.json").read_bytes())
    config["audio_model"]["name"] = str(assets / "muq-audio")
    config["text_model"]["name"] = str(assets / "xlm-roberta-base")
    model = MuQMuLan(config)
    state = torch.load(assets / "mulan/pytorch_model.bin", map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    model.cuda().eval()

    def score(audio, queries):
        text = model(texts=[query for _, query in queries]).cpu().numpy()
        vectors = []
        for data in audio:
            sample = torch.from_numpy(waveform(data, 24000)).unsqueeze(0).cuda()
            vectors.append(model(wavs=sample)[0].cpu().numpy())
        return cosine(vectors, text)

    return score


def clamp3(assets, torch, scratch):
    project = assets / "clamp3"
    sys.path[:0] = [str(project / "code"), str(project / "preprocessing/audio")]
    import config
    from hf_pretrains import HuBERTFeature, MusicHubertConfig, MusicHubertModel

    # The full inference checkpoint supplies the symbolic tower too.
    checkpoint, = (assets / "saas").glob("*.pth")
    config.CLAMP3_WEIGHTS_PATH = str(checkpoint)
    config.CLAMP3_LOAD_M3 = False
    config.TEXT_MODEL_NAME = str(assets / "xlm-roberta-base")
    empty = scratch / "empty"
    empty.mkdir()
    previous_argv = sys.argv
    try:
        sys.argv = ["extract_clamp3.py", str(empty), str(empty), "--get_global"]
        extraction = runpy.run_path(str(project / "code/extract_clamp3.py"))
    finally:
        sys.argv = previous_argv
    preprocessing = runpy.run_path(str(project / "preprocessing/audio/extract_mert.py"))
    mert_dir = assets / "mert"
    mert_model = MusicHubertModel(MusicHubertConfig.from_pretrained(mert_dir))
    state = torch.load(mert_dir / "pytorch_model.bin", map_location="cpu", weights_only=True)
    # PyTorch's parametrized weight norm stores the same tensors under new keys.
    convolution = "encoder.pos_conv_embed.conv."
    for legacy, current in (("weight_g", "original0"), ("weight_v", "original1")):
        state[convolution + "parametrizations.weight." + current] = state.pop(convolution + legacy)
    mert_model.load_state_dict(state)
    with patch.object(MusicHubertModel, "from_pretrained", return_value=mert_model):
        mert = HuBERTFeature(str(mert_dir), 24000, force_half=False,
                             processor_normalize=True).cuda().eval()

    def score(audio, queries):
        embed = extraction["extract_feature"]
        text_path = scratch / "query.txt"
        text = []
        for _, query in queries:
            text_path.write_text(query, encoding="utf-8")
            text.append(embed(str(text_path)).cpu().numpy())
        audio_path = scratch / "audio.wav"
        feature_path = scratch / "audio.npy"
        vectors = []
        for data in audio:
            audio_path.write_bytes(data)
            features = preprocessing["mert_infr_features"](mert, str(audio_path), torch.device("cuda"))
            if features is None:
                raise ValueError("upstream MERT preprocessing failed")
            np.save(feature_path, features.cpu().numpy())
            vectors.append(embed(str(feature_path)).cpu().numpy())
        return cosine(vectors, text)

    return score


@contextmanager
def open_model(method, assets, *, require_gpu_name="NVIDIA RTX A6000"):
    import torch

    if any(os.environ.get(key) != "1" for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE")):
        raise ValueError("set HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1")
    if torch.cuda.device_count() != 1 or (
        require_gpu_name is not None and torch.cuda.get_device_name() != require_gpu_name
    ):
        expected = require_gpu_name or "one CUDA GPU"
        raise ValueError(f"expose one {expected} via CUDA_VISIBLE_DEVICES")
    check_assets(method, assets)
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)
    with TemporaryDirectory(prefix="rm005-") as temporary, torch.no_grad():
        original = Path.cwd()
        try:
            os.chdir(temporary)
            if method == "clamp3":
                yield clamp3(assets, torch, Path(temporary))
            else:
                yield {"panns": panns, "mulan": mulan}[method](assets, torch)
        finally:
            os.chdir(original)
