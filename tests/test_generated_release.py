"""Expanded matrix, provenance, resume and portable release regression checks."""
import json
from pathlib import Path

import numpy as np
import pytest

from musa.generated.artifacts import load_bundle
from musa.generated.models import Generator
from musa.generated.runner import initialize, execute, object_file, prompt
from musa.retrieval.contracts import configuration_hash, file_hash
from scripts.release_generated import build, verify
from scripts.report_prompt_coherence import CONFIG

ROOT=Path(__file__).resolve().parents[1]


def fixture(tmp_path):
    bundles=[]; evidence=[]
    for name, expansion in [('original',False),('expansion',True)]:
        bundle=tmp_path/name
        initialize(bundle,ROOT,name,expansion=expansion)
        manifest, records=load_bundle(bundle/'manifest.json')
        e=tmp_path/f'{name}-timbre.json'
        e.write_text(json.dumps(dict(schema_version='musa-timbre-evidence-1',manifest_sha256=file_hash(bundle/'manifest.json'),configuration_sha256=file_hash(CONFIG),attempts=[])))
        bundles.append(bundle);evidence.append(e)
    return bundles+evidence


def test_matrix_original_reuse_and_prompts(tmp_path):
    args=fixture(tmp_path)
    plan=json.loads((ROOT/'benchmarks/generated-expansion-v1/attempt-plan.json').read_text())
    old=json.loads((ROOT/'benchmarks/generated-v1/attempt-plan.json').read_text())
    slots=[(r['family_id'],r.get('prompt_template','A'),r['seed']) for r in old['attempts']+plan['attempts']]
    assert len(slots)==len(set(slots))==192
    assert len(plan['attempts'])==144
    assert all(r['seed'] in (44,45) or r['prompt_template']=='B' for r in plan['attempts'])
    _,records=load_bundle(args[1]/'manifest.json')
    for r in records.values():
        if r.kind=='request':
            assert r.prompt==prompt(next(row for row in plan['attempts'] if row['attempt_id']==r.attempt_id))
            assert r.prompt_template in ('A','B')
    # Historical import remains available.
    from musa.generated.inventory_models import Request as InventoryRequest
    assert InventoryRequest is not None


def test_release_missing_pairs_relocation_and_corruption(tmp_path):
    args=fixture(tmp_path)
    destination=tmp_path/'release'
    receipt=build(*args,destination)
    assert receipt['attempts']==192 and receipt['source_unchanged'] and receipt['relocation_verified']
    report=json.loads((destination/'report.json').read_text())
    assert len(report['matched_templates'])==96
    assert all(p['metrics']['bpm']['B_minus_A'] is None for p in report['matched_templates'])
    assert len(report['seed_variation'])==48
    with pytest.raises(FileExistsError):build(*args,destination)
    with pytest.raises(ValueError,match='outside'):build(*args,args[0]/'bad')
    (destination/'prompt-labels.json').write_text('corrupt')
    with pytest.raises(ValueError,match='checksum'):verify(destination)


def test_expansion_interruption_resume(tmp_path):
    bundle=tmp_path/'expansion';initialize(bundle,ROOT,'expanded',expansion=True)
    env=object_file(bundle,b'test environment','.json')
    generator=Generator(identifier='test',revision='test',checkpoint_sha256='a'*64,license_reference='test',environment=env,configuration={},configuration_sha256=configuration_hash({}),device='cpu')
    def crash(stage):
        if stage=='running_committed':raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):execute(bundle,generator,lambda r:(np.zeros((10,2),dtype='float32'),10),1,hook=crash)
    assert execute(bundle,generator,lambda r:pytest.fail('no inference'),0)['states']['interrupted_uncertain']==1
    assert execute(bundle,generator,lambda r:(np.zeros((10,2),dtype='float32'),10),1)['states']['usable']==1


def test_frozen_plan_and_prompt_catalog():
    from musa.generated.artifacts import EXPANSION_PLAN_SHA256, PLAN_SHA256
    assert file_hash(ROOT/'benchmarks/generated-v1/attempt-plan.json')==PLAN_SHA256
    assert file_hash(ROOT/'benchmarks/generated-expansion-v1/attempt-plan.json')==EXPANSION_PLAN_SHA256
    plan=json.loads((ROOT/'benchmarks/generated-expansion-v1/attempt-plan.json').read_text())
    catalog=json.loads((ROOT/'benchmarks/generated-expansion-v1/prompts.json').read_text())
    assert catalog=={r['attempt_id']:prompt(r) for r in plan['attempts']}
    receipt=json.loads((ROOT/'benchmarks/generated-expansion-v1/freeze.json').read_text())
    assert receipt['prompts_sha256']==file_hash(ROOT/'benchmarks/generated-expansion-v1/prompts.json')


def test_failed_generation_retained_and_original_manifest_preserved(tmp_path):
    args=fixture(tmp_path)
    bundle=args[1]
    env=object_file(bundle,b'test environment','.json')
    generator=Generator(identifier='test',revision='test',checkpoint_sha256='a'*64,license_reference='test',environment=env,configuration={},configuration_sha256=configuration_hash({}),device='cpu')
    def fail(request):raise RuntimeError('test failure retained')
    execute(bundle,generator,fail,1)
    evidence=json.loads(args[3].read_text());evidence['manifest_sha256']=file_hash(bundle/'manifest.json');args[3].write_text(json.dumps(evidence))
    destination=tmp_path/'release'
    build(*args,destination)
    assert file_hash(args[0]/'manifest.json')==file_hash(destination/'bundles/original/manifest.json')
    report=json.loads((destination/'report.json').read_text())
    assert report['states']['generation_failed']==1
    failed=next(r for r in report['attempts'] if r['attempt_state']=='generation_failed')
    assert failed['audio_path'] is None
    assert failed['coherence']['duration']['reason']=='absent_audio:generation_failed'
    assert all(p['metrics']['duration']['B_minus_A'] is None for p in report['matched_templates'])


def test_saved_timbre_verifier_avoids_inference(tmp_path,monkeypatch):
    import sys
    from scripts import verify_prompt_coherence
    args=fixture(tmp_path)
    def forbidden(*args,**kwargs):pytest.fail('saved-evidence replay must not initialize encoder')
    monkeypatch.setattr(verify_prompt_coherence,'ClapEncoder',forbidden)
    output=tmp_path/'replayed'
    monkeypatch.setattr(sys,'argv',['verify','--bundle',str(args[0]),'--output',str(output),'--timbre-evidence',str(args[2])])
    verify_prompt_coherence.main()
    receipt=json.loads((output/'verification.json').read_text())
    assert receipt['attempts']==48 and receipt['source_unchanged'] and receipt['byte_identical_exports']
