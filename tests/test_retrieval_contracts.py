import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

from musa.retrieval.contracts import (
    Descriptors, Failure, FileReference, Manifest, Measurement, Membership,
    Observation, Provenance, Query, RankedResult, Response, Sample, Tempo,
    adapt_audited_catalogs, configuration_hash, file_hash, preferred_bpm,
    resolve_path, validate_artifact, write_table,
)

H = 'a'*64
P = dict(source='annotation',reference='audit.parquet',row=0,transformation='retained')


def sample(sid=1, **kwargs):
    membership = Membership(sample_id=f'fsld:{sid}',catalog='proxy',row=0,legacy_id=H,audio_path=f'audio/{sid}.wav',
        role='bass',bpm=120.,key='Dm',text_tags='bass',labels={f:Provenance(**P) for f in ('role','bpm','key')})
    return Sample(sample_id=f'fsld:{sid}',source_sound_id=sid,audio_sha256=H,memberships=[membership],**kwargs)


@pytest.mark.parametrize('payload',[
    {}, {'text':'  '}, {'text':'x','unknown':1}, {'role':'other'}, {'language':'it','text':'x'},
    {'bpm':{'target':True}}, {'bpm':{'target':'120'}}, {'bpm':{'target':0}},
    {'bpm':{'target':float('inf')}}, {'bpm':{'target':120,'tolerance':-1}},
    {'bpm':{'target':120,'tolerance':1.1}}, {'top_k':False,'text':'x'},
    {'top_k':1.5,'text':'x'}, {'top_k':0,'text':'x'}, {'key':'C major'},
    {'key':'H'}, {'key':'C##'}, {'key':'C m'}, {'lfer':{}},
    {'lfer':{'lower':1.1}}, {'rms_mean':{'upper':-1}},
    {'spectral_centroid_hz':{'lower':2,'upper':1}}, {'rms_mean':{'upper':float('nan')}},
])
def test_invalid_queries(payload):
    with pytest.raises(ValidationError):
        Query.model_validate(payload)


def test_defaults_roundtrip_schema_tempo():
    q = Query(key=' f#M ',bpm=Tempo(target=100))
    assert q.key == 'F#m' and q.top_k == 5 and q.language == 'en'
    assert q.bpm.tolerance == .04 and not q.bpm.half_double
    assert Query.model_validate_json(q.model_dump_json()) == q
    assert Query.model_json_schema()['additionalProperties'] is False
    assert q.bpm.matching_multiplier(96) == 1
    assert q.bpm.matching_multiplier(104) == 1
    assert q.bpm.matching_multiplier(50) is None
    with pytest.raises(ValidationError):q.bpm.matching_multiplier(True)
    with pytest.raises(ValidationError):q.bpm.matching_multiplier('100')
    assert Tempo(target=100,half_double=True).matching_multiplier(50) == 2
    assert Tempo(target=100,half_double=True).matching_multiplier(200) == .5
    assert Query(key='db').key == 'Db'
    assert Query(key='DB').key == 'Db'


@pytest.mark.parametrize('path',['/x','../x','a/../b','C:/x','C:x','a\\b','a//b','./x',''])
def test_paths(path,tmp_path):
    with pytest.raises(ValueError):
        resolve_path(tmp_path,path)


def test_symlink_escape(tmp_path):
    (tmp_path/'link').symlink_to(tmp_path.parent,target_is_directory=True)
    with pytest.raises(ValueError): resolve_path(tmp_path,'link/outside')


def result(sid=1,rank=1,score=0.):
    s=sample(sid)
    return RankedResult(sample_id=s.sample_id,audio_path=s.memberships[0].audio_path,rank=rank,
        labels=s.memberships[0],fused_score=score,observations=[])


def response(results=None,**kwargs):
    return Response(query=Query(text='bass'),artifact_references=['manifest.json'],configuration_reference='config.json',
        ranking_score='fused_score',candidate_count=2,results=results or [],diagnostics=[],**kwargs)


def test_results():
    r=response([result(),result(2,2)])
    assert r.results[0].dense_score is None and r.results[0].fused_score == 0
    assert Response.model_validate_json(r.model_dump_json()) == r
    assert response().results == []
    for rows in ([result(rank=2)],[result(),result(1,2)],[result(2),result(1,2)], [result(score=0),result(2,2,1)]):
        with pytest.raises(ValidationError): response(rows)
    with pytest.raises(ValidationError): result(score=float('inf'))
    with pytest.raises(ValidationError): RankedResult.model_validate({**result().model_dump(),'sample_id':'fsld:2'})
    with pytest.raises(ValidationError): result().model_validate({**result().model_dump(),'audio_path':'wrong.wav'})
    with pytest.raises(ValidationError): Provenance(**{**P,'source':' '})


def test_constraint_diagnostics():
    data=response().model_dump();data['query']={'role':'bass'}
    data['diagnostics']=[dict(field='role',passed=1,failed=0,missing=1)]
    r=result().model_dump();r['observations']=[dict(field='role',status='passed',value='bass',source='annotation')]
    data['results']=[r]
    assert Response.model_validate(data)
    data['results'][0]['observations'][0]['status']='missing'
    with pytest.raises(ValidationError): Response.model_validate(data)
    with pytest.raises(ValidationError): Observation(field='key',status='missing',value=None,source=None)


def descriptors(s):
    def m(value): return Measurement(value=value,provenance=Provenance(**P))
    return Descriptors(sample_id=s.sample_id,audio_sha256=s.audio_sha256,estimated_bpm=m(100),lfer=m(.5),spectral_centroid_hz=m(1000),rms_mean=m(.1))


def test_measurements():
    s=sample();d=descriptors(s)
    assert preferred_bpm(s.memberships[0],d) == (120,'annotated')
    member=s.memberships[0].model_copy(update={'bpm':None})
    assert preferred_bpm(member,d) == (100,'estimated')
    assert preferred_bpm(member) == (None,None)
    with pytest.raises(ValidationError): Measurement(value=None,provenance=Provenance(**P))
    with pytest.raises(ValidationError): Descriptors.model_validate({**d.model_dump(),'lfer':{**d.lfer.model_dump(),'value':2}})


def manifest(tmp_path,kind='samples',records=None,failures=None):
    records=records if records is not None else [sample(),sample(2)]
    (tmp_path/'input.json').write_text('{}')
    path=tmp_path/('out.npy' if kind=='embeddings' else 'out.parquet')
    if kind=='embeddings': np.save(path,np.zeros((len(records),3),dtype='float32'))
    else: write_table(records,path)
    return Manifest(kind=kind,output=FileReference(path=path.name,sha256=file_hash(path)),
        inputs=[FileReference(path='input.json',sha256=file_hash(tmp_path/'input.json'))],
        sample_ids=[r.sample_id for r in records],audio_sha256=[r.audio_sha256 for r in records],
        extraction_configuration={},configuration_sha256=configuration_hash({}),producer='tests',code_version='test',
        preprocessing={},shape=[len(records),3] if kind=='embeddings' else [len(records)],
        dtype='float32' if kind=='embeddings' else None,model_identifier='declared-model' if kind=='embeddings' else None,
        failures=failures or [])


def test_table_and_manifest_roundtrip(tmp_path):
    m=manifest(tmp_path)
    assert validate_artifact(m,tmp_path)==[sample(),sample(2)]
    assert Manifest.model_validate_json(m.model_dump_json())==m
    assert Manifest.model_json_schema()
    records=[descriptors(sample()),descriptors(sample(2))]
    d=manifest(tmp_path,'descriptors',records)
    assert validate_artifact(d,tmp_path,samples=[sample(),sample(2)])==records


@pytest.mark.parametrize('change',['duplicate','reorder','missing','hash','shape','nan','input_hash','audio','failure'])
def test_embedding_rejections(tmp_path,change):
    m=manifest(tmp_path,'embeddings');data=m.model_dump()
    if change=='duplicate':data['sample_ids']=['fsld:1','fsld:1']
    elif change=='reorder':data['sample_ids'].reverse()
    elif change=='missing':data['sample_ids']=data['sample_ids'][:1];data['audio_sha256']=data['audio_sha256'][:1];data['shape'][0]=1
    elif change=='hash':data['output']['sha256']='b'*64
    elif change=='shape':data['shape']=[2,4]
    elif change=='nan':
        np.save(tmp_path/'out.npy',np.full((2,3),np.nan,dtype='float32'));data['output']['sha256']=file_hash(tmp_path/'out.npy')
    elif change=='input_hash':(tmp_path/'input.json').write_text('changed')
    elif change=='audio':data['audio_sha256'][0]='b'*64
    elif change=='failure':data['failures']=[dict(sample_id='fsld:3',audio_sha256=H,reason='corrupt')]
    with pytest.raises((ValueError,ValidationError)):
        validate_artifact(Manifest.model_validate(data),tmp_path,samples=[sample(),sample(2)])


def test_embedding_failures_and_reordered_table(tmp_path):
    m=manifest(tmp_path,'embeddings',records=[sample(2)],failures=[Failure(sample_id='fsld:1',audio_sha256=H,reason='corrupt')])
    assert validate_artifact(m,tmp_path,samples=[sample(),sample(2)]).shape==(1,3)
    m=manifest(tmp_path)
    frame=pd.read_parquet(tmp_path/'out.parquet').iloc[::-1]
    frame.to_parquet(tmp_path/'out.parquet',index=False)
    m=Manifest.model_validate({**m.model_dump(),'output':dict(path='out.parquet',sha256=file_hash(tmp_path/'out.parquet'))})
    with pytest.raises(ValueError): validate_artifact(m,tmp_path)


def test_json_fixtures():
    root=Path(__file__).parent/'fixtures/contracts'
    for path in root.glob('*.json'):
        data=json.loads(path.read_text())
        model={'query':Query,'response':Response,'manifest':Manifest}[path.name.split('-')[0]]
        if '-invalid-' in path.name:
            with pytest.raises(ValidationError):model.model_validate(data)
        else:
            obj=model.model_validate(data)
            assert model.model_validate_json(obj.model_dump_json())==obj


def synthetic_audit(root):
    identities=[];fields=[]
    for catalog in ('proxy','full'):
        rows=[]
        for i,sid in enumerate((1,2)):
            role='keys' if catalog=='full' and sid==1 else 'bass'
            row=dict(sample_id=H if catalog=='proxy' else f'fsld_full_{sid}',file_path=f'{catalog}/{sid}.wav',role=role,bpm_gt=120.,key_gt='Dm',text_tags='loop')
            rows.append(row)
            identities.append(dict(catalog=catalog,row=i,sample_id=row['sample_id'],source_sound_id=sid,file_path=row['file_path'],sha256=H,traceable=True))
            for field,value in [('role',role),('bpm',120.),('key','Dm')]:
                fields.append(dict(catalog=catalog,row=i,sample_id=row['sample_id'],source_sound_id=sid,field=field,corrected_value=json.dumps(value),
                    role_origin='annotation_mapping',transformation='retained',eligible=True,exclusion_reasons_json='[]',policy_version='test'))
        pd.DataFrame(rows).to_parquet(root/f'fsld_{catalog}_catalog.corrected.parquet')
    pd.DataFrame(identities).to_parquet(root/'identity_crosswalk.parquet')
    pd.DataFrame(fields).to_parquet(root/'field_provenance.parquet')


def test_catalog_adapter_preserves_identity_labels_and_duplicate_bytes(tmp_path):
    synthetic_audit(tmp_path)
    records=adapt_audited_catalogs(tmp_path)
    assert len(records)==2 and records[0].audio_sha256==records[1].audio_sha256
    assert records[0].sample_id=='fsld:1' and records[1].sample_id=='fsld:2'
    assert [m.role for m in records[0].memberships]==['bass','keys']
    assert [m.legacy_id for m in records[0].memberships]==[H,'fsld_full_1']
    assert Sample.model_validate_json(records[0].model_dump_json())==records[0]


@pytest.mark.parametrize('change',['label','hash','id','rows','provenance'])
def test_catalog_adapter_rejects_mismatch(tmp_path,change):
    synthetic_audit(tmp_path)
    name='field_provenance.parquet' if change=='provenance' else 'identity_crosswalk.parquet' if change in ('hash','id') else 'fsld_full_catalog.corrected.parquet'
    frame=pd.read_parquet(tmp_path/name)
    if change=='label':frame.loc[0,'role']='lead'
    elif change=='hash':frame.loc[2,'sha256']='b'*64
    elif change=='id':frame.loc[0,'sample_id']='wrong'
    elif change=='rows':frame=frame.iloc[::-1].reset_index(drop=True)
    else:frame=pd.concat([frame.iloc[:1],frame.iloc[:-1]],ignore_index=True)
    frame.to_parquet(tmp_path/name,index=False)
    with pytest.raises(ValueError):adapt_audited_catalogs(tmp_path)


def test_additional_artifact_integrity(tmp_path):
    from musa.retrieval.contracts import verify_sample_audio
    s=sample()
    (tmp_path/'audio').mkdir()
    (tmp_path/'audio/1.wav').write_bytes(b'audio')
    with pytest.raises(ValueError):verify_sample_audio([s],tmp_path)
    data=s.model_dump();data['audio_sha256']=file_hash(tmp_path/'audio/1.wav')
    verify_sample_audio([Sample.model_validate(data)],tmp_path)
    m=manifest(tmp_path)
    for update in ({'configuration_sha256':'b'*64},{'preprocessing':{'rate':float('inf')}},
                   {'output':{'path':'../samples.parquet','sha256':H}}):
        with pytest.raises(ValidationError):Manifest.model_validate({**m.model_dump(),**update})
    frame=pd.read_parquet(tmp_path/'out.parquet')
    data=json.loads(frame.loc[0,'record_json']);data['sample_id']='fsld:2'
    frame.loc[0,'record_json']=json.dumps(data);frame.to_parquet(tmp_path/'out.parquet',index=False)
    m=Manifest.model_validate({**m.model_dump(),'output':dict(path='out.parquet',sha256=file_hash(tmp_path/'out.parquet'))})
    with pytest.raises(ValidationError):validate_artifact(m,tmp_path)


def test_embedding_dtype_and_failure_accounting(tmp_path):
    m=manifest(tmp_path,'embeddings')
    for update in ({'dtype':'int32'},{'dtype':'unknown'}, {'model_identifier':None},
                   {'failures':[dict(sample_id='fsld:1',audio_sha256=H,reason='error')]}):
        with pytest.raises(ValidationError): Manifest.model_validate({**m.model_dump(),**update})
    with pytest.raises(ValueError):validate_artifact(m,tmp_path)
    with pytest.raises(ValidationError):Observation(field='bpm',status='passed',value=120,source='annotated',tempo_multiplier=True)
