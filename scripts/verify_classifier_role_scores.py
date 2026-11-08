#!/usr/bin/env python3
"""Independently verify the role adapter through its CLI and optional live audio.

Use .venv-screening with the local project installed (--no-deps -e .) for --live.
All temporary outputs remain under ignored data/; native evidence is read-only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from musa.screening import aggregate_role_scores, load_role_mapping

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'benchmarks/classifier-feasibility-v3/essentia-heldout.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_check(native, exported, mapping):
    if len(native['predictions']) != len(exported['predictions']):
        raise ValueError('prediction count changed')
    vectors=np.asarray([p['scores'] for p in native['predictions']],dtype=np.float64)
    maximum=0.
    for original, augmented in zip(native['predictions'],exported['predictions']):
        if any(augmented[k]!=value for k,value in original.items()):
            raise ValueError('native prediction changed')
    for role, labels in mapping['roles'].items():
        actual=[p['musa_role_aggregation']['role_scores'][role] for p in exported['predictions']]
        if not labels:
            if any(value is not None for value in actual):
                raise ValueError('unsupported role became numeric')
            continue
        # Independent NumPy column sum; does not call the production summation helper.
        expected=vectors[:,[native['vocabulary'].index(label) for label in labels]].sum(axis=1)
        error=float(np.max(np.abs(expected-np.asarray(actual))))
        maximum=max(maximum,error)
        if not np.allclose(expected,actual,rtol=0,atol=1e-12):
            raise ValueError('independent column sum disagrees: '+role)
    return maximum


def verify(live=False):
    work=Path(tempfile.mkdtemp(prefix='role-sums-verification-',dir=ROOT/'data/processed'))
    source_hash=digest(SOURCE)
    native=json.loads(SOURCE.read_text())
    mapping=load_role_mapping()
    command=[sys.executable,str(ROOT/'scripts/aggregate_classifier_roles.py')]
    output=work/'roles.json'
    def cli(source,target):
        return subprocess.run(command+['--input',str(source),'--output',str(target)],capture_output=True,text=True)
    exported=cli(SOURCE,output)
    if exported.returncode:
        raise RuntimeError(exported.stderr)
    artifact=json.loads(output.read_text())
    error=independent_check(native,artifact,mapping)
    before=digest(output)
    overwrite=cli(SOURCE,output)
    if overwrite.returncode!=2 or digest(output)!=before:
        raise ValueError('overwrite protection failed')
    bad=work/'invalid-native.json'
    malformed=json.loads(SOURCE.read_text())
    malformed['predictions'][0]['scores'][0]=float('nan')
    bad.write_text(json.dumps(malformed))
    invalid=cli(bad,work/'invalid-output.json')
    if invalid.returncode!=2 or (work/'invalid-output.json').exists():
        raise ValueError('invalid-input handling failed')
    failure=work/'failed-native.json'
    failed=dict(vocabulary=native['vocabulary'],predictions=[dict(id='fixture-failed',scores=None,error='decode failed')])
    failure.write_text(json.dumps(failed))
    if cli(failure,work/'failed-export.json').returncode:
        raise ValueError('failure fixture did not export')
    propagated=json.loads((work/'failed-export.json').read_text())['predictions'][0]['musa_role_aggregation']
    if any(v is not None for v in propagated['role_scores'].values()) or propagated['error']!='decode failed':
        raise ValueError('failure did not remain unknown')
    result=dict(state='functional verification; not role-accuracy validation',
        source_sha256=source_hash,records=len(native['predictions']),independent_sum_max_abs_error=error,
        cli_success=True,overwrite_rejected=True,invalid_input_rejected=True,failure_preserved=True,
        workdir=str(work),live_audio=[])
    if live:
        # Reuse the audited fixed checkpoint/preprocessing path, without changing it.
        from validate_instrument_presence import setup_model
        vocab,load,predict,_=setup_model('essentia')
        if vocab!=native['vocabulary']:
            raise ValueError('live native vocabulary differs')
        refs=json.loads((ROOT/'benchmarks/classifier-feasibility-v3/heldout.json').read_text())
        selected=[next(r for r in refs if r['primary_target']==t and r['primary_label']==y)
                  for t,y in [('piano',1),('guitar',1),('piano',0)]]
        saved={p['id']:p for p in native['predictions']}
        for row in selected:
            path=ROOT/row['path']
            if digest(path)!=row['sha256']:
                raise ValueError('source audio changed')
            scores=np.asarray(predict(load(path)))
            replay_error=float(np.max(np.abs(scores-np.asarray(saved[row['id']]['scores']))))
            if replay_error>1e-6:
                raise ValueError('live inference no longer reproduces saved scores')
            roles=aggregate_role_scores(vocab,scores)
            record=dict(id=row['id'],scores=scores.tolist(),error=None,musa_role_aggregation=roles)
            sum_error=independent_check(dict(vocabulary=vocab,predictions=[dict(id=row['id'],scores=scores.tolist(),error=None)]),dict(predictions=[record]),mapping)
            result['live_audio'].append(dict(id=row['id'],source_sha256=row['sha256'],
                native_replay_max_abs_error=replay_error,independent_sum_max_abs_error=sum_error,
                role_scores=roles['role_scores']))
    if digest(SOURCE)!=source_hash:
        raise ValueError('native ledger changed during verification')
    (work/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live',action='store_true',help='Also replay three reference audio files through pinned Essentia')
    verify(p.parse_args().live)
