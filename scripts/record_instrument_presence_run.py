#!/usr/bin/env python3
"""Write final v2 provenance after complete metric replay; never alter v1."""
from datetime import datetime, timezone
import importlib.metadata
from pathlib import Path
import platform
import subprocess

from validate_instrument_presence import ROOT, OUT, V1, DATA, read
from validate_instrument_classifiers import digest, save


def main():
    for line in (OUT/'v1.sha256').read_text().splitlines():
        expected,path=line.split(maxsplit=1)
        if digest(ROOT/path.strip())!=expected:
            raise ValueError('v1 artifacts changed')
    for name in ['panns','essentia']:
        for split in ['development','heldout']:
            if len(read(OUT/f'{name}-{split}.json')['predictions'])!=len(read(OUT/f'{split}.json')):
                raise ValueError('incomplete inference')
    logs=['prepare.log','panns-audit.log','essentia-audit.log','panns-development.log',
          'panns-heldout.log','essentia-development.log','essentia-heldout.log','download.log']
    sources=['scripts/validate_instrument_presence.py','scripts/audit_instrument_inference.py',
             'scripts/report_instrument_presence.py','scripts/record_instrument_presence_run.py',
             'scripts/validate_instrument_classifiers.py','requirements/screening.lock']
    packages=['essentia-tensorflow','panns-inference','torch','numpy','librosa','soundfile']
    value=dict(recorded_at=datetime.now(timezone.utc).isoformat(),
        revision_before_final_report=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        protocol_commit='e361c32',reference_commit='c605666',
        threshold_commits={'panns':'d99aea8','essentia':'0d967dc'},
        python=platform.python_version(),platform=platform.platform(),device='cpu',threads=4,
        packages={p:importlib.metadata.version(p) for p in packages},
        sources_sha256={p:digest(ROOT/p) for p in sources},
        models_sha256=read(V1/'panns.json')['models']|read(V1/'essentia.json')['models'],
        logs_sha256={str((DATA/p).relative_to(ROOT)):digest(DATA/p) for p in logs},
        artifacts_sha256={p.name:digest(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='run.json'},
        generated_audio_tested=False,
        limits='Descriptive CPU timings; overlapping development model passes. No independent golden model output, no exhaustive training overlap audit, no generated-domain or exclusivity validation.')
    save(OUT/'run.json',value)


if __name__=='__main__':
    main()
