"""Prompt labels stay separate from measurements and abstaining classifiers."""
import copy
import json

import numpy as np
import pytest

from scripts.report_prompt_coherence import (
    CONFIG, assess, competition, deviation, evidence_status, export, score_timbres,
)
from musa.generated.analysis import process
from musa.generated.artifacts import load_bundle
from musa.generated.runner import execute
from musa.retrieval.contracts import file_hash
from test_generated_analysis import bundle
from test_generated_assessment import snapshot


def test_deviations_competition_and_conflicting_history():
    assert deviation(9,10) == dict(observed=9,target=10,signed=-1,absolute=1,relative=-.1)
    assert competition(dict(bass=.4,drums=.4,keys=.5,lead=.1),'bass') == dict(
        status='available', scores=dict(bass=.4,drums=.4,keys=.5,lead=.1),
        requested_score=.4,rank=2,tied_alternatives=['drums'],margin=.4-.5)
    with pytest.raises(ValueError):
        competition(dict(a=float('nan'),b=0),'a')
    assert evidence_status([],lambda c:c) == 'unavailable'
    assert evidence_status([dict(status='available',v=1),dict(status='available',v=2)],lambda c:c['v']) == 'conflicting'
    assert evidence_status([dict(status='available',v=1),dict(status='unavailable')],lambda c:c['v']) == 'available_with_unavailable_history'


def test_real_joins_missing_optional_diagnostics_and_replay(bundle,tmp_path):
    root,cache,encoder = bundle
    before=snapshot(root)
    report=assess(root)
    assert len(report['attempts']) == 48
    assert report['attempts'][0]['coherence']['bpm']['status'] == 'unavailable'
    assert report['attempts'][2]['coherence']['duration']['reason'] == 'absent_audio:scheduled'
    process(root,cache,encoder)
    before=snapshot(root)
    out=tmp_path/'out'
    report=export(root,out)
    first=snapshot(out)
    assert export(root,out)==report and snapshot(out)==first and snapshot(root)==before
    row=report['attempts'][0]
    assert row['labels']['provenance']=='prompt-derived'
    assert row['labels']['role']=='bass'
    assert row['coherence']['key']==dict(status='not_requested')
    assert row['coherence']['optional_diagnostics']=='not_required'
    role=row['coherence']['role']['comparisons'][0]
    assert role['rank']==1 and role['classifier']['decision'] is None
    assert role['classifier']['generated_domain_validation_receipt'] is None
    assert row['audio_sha256'] and row['request_id']=='request-planned-001'
    with pytest.raises(ValueError,match='outside'):
        export(root,root/'output')
    _,records=load_bundle(root/'manifest.json')
    audio=records[row['audio_id']]
    (root/audio.file.path).write_bytes(b'tampered')
    with pytest.raises(ValueError,match='hash mismatch'):
        assess(root)


def test_timbre_scoring_failures_and_join_validation(bundle):
    root,cache,encoder=bundle
    process(root,cache,encoder)
    class TimbreEncoder:
        def text(self,prompts):
            assert len(prompts)==2
            return np.eye(512,dtype=np.float32)[:2]
        def audio(self,wave):
            return np.eye(512,dtype=np.float32)[:1]
        def metadata(self):
            return dict(test_only=True)
    evidence=score_timbres(root,TimbreEncoder())
    report=assess(root,evidence)
    assert report['attempts'][0]['coherence']['timbre']['rank']==1
    assert report['attempts'][0]['coherence']['timbre']['margin']==1
    broken=copy.deepcopy(evidence)
    broken['attempts'][0]['audio_sha256']='a'*64
    with pytest.raises(ValueError,match='identity/hash'):
        assess(root,broken)
    broken=copy.deepcopy(evidence)
    broken['attempts'].append(broken['attempts'][0])
    with pytest.raises(ValueError,match='duplicate'):
        assess(root,broken)
    broken=copy.deepcopy(evidence)
    broken['configuration_sha256']='b'*64
    with pytest.raises(ValueError,match='configuration'):
        assess(root,broken)
    class Failing(TimbreEncoder):
        def audio(self,wave):
            raise RuntimeError('test runtime failure')
    failed=assess(root,score_timbres(root,Failing()))
    assert failed['attempts'][0]['coherence']['timbre']==dict(status='unavailable',reason='RuntimeError: test runtime failure')


def test_failed_attempts_and_bpm_alternatives(bundle,monkeypatch):
    root,cache,encoder=bundle
    _,records=load_bundle(root/'manifest.json')
    generator=records['attempt-planned-001'].generator
    def generate(request):
        raise RuntimeError('test generation failed')
    execute(root,generator,generate,48)
    process(root,cache,encoder)
    report=assess(root)
    assert report['summary']['attempts']==48
    assert report['attempts'][-1]['labels']['timbre']=='monophonic synthesizer'
    assert report['attempts'][-1]['coherence']['bpm']['reason']=='absent_audio:generation_failed'
    # Inject already validated audit evidence to isolate optional/multiple-history reporting.
    from scripts import report_prompt_coherence as module
    original=module.audit(root)
    row=original['attempts'][0]
    d=row['descriptors'][0]
    d['estimated_bpm']['value']=40
    for name in ('lfer','spectral_centroid_hz','rms_mean','chroma'):
        d[name]=None
    monkeypatch.setattr(module,'audit',lambda _:original)
    report=assess(root)
    bpm=report['attempts'][0]['coherence']['bpm']['comparisons'][0]
    assert bpm['direct']['signed']==-40
    assert bpm['direct']['relative']==-.5
    assert bpm['half_requested']['absolute']==0
    assert bpm['double_requested']['signed']==-120
    other=copy.deepcopy(d)
    other['record_id']='other-test-evidence'
    other['estimated_bpm']['value']=160
    row['descriptors'].append(other)
    report=assess(root)
    assert report['attempts'][0]['coherence']['bpm']['status']=='conflicting'
    assert len(report['attempts'][0]['coherence']['bpm']['comparisons'])==2
