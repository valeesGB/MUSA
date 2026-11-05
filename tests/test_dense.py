import json
import shutil
import numpy as np
import pytest
import soundfile as sf
from musa.retrieval.dense import extract_embeddings,load_embeddings,DenseIndex,verify_query_encoder
from test_clap import sample,FakeEncoder

@pytest.fixture
def source(tmp_path):
    path=tmp_path/'a.wav'; sf.write(path,np.ones(100),48000)
    return [sample(path,2,'bass'),sample(path,1,'bass')],tmp_path

def test_resume_transfer_and_ties(source):
    samples,root=source; bundle=root/'bundle'; encoder=FakeEncoder()
    assert extract_embeddings(samples,bundle,root,encoder,max_new=1)['complete']
    # Same audio bytes share a reusable entry, so both are already cached.
    result=extract_embeddings(samples,bundle,root,encoder)
    assert result['cache_hits']==2
    copied=root/'copied'; shutil.copytree(bundle,copied)
    assert verify_query_encoder(copied,encoder)['passed']
    index=DenseIndex(copied,root)
    hits=index.search(encoder.text(['x'])[0])
    assert [h.sample_id for h in hits]==['fsld:1','fsld:2']
    assert all(h.score==1 for h in hits)
    assert len(index.search(encoder.text(['x'])[0],candidate_ids=['fsld:2']))==1
    with pytest.raises(ValueError): index.search(encoder.text(['x'])[0],candidate_ids=['fsld:99'])
    with pytest.raises(ValueError,match='stale'): extract_embeddings(samples[::-1],bundle,root,encoder)

def test_failure_retry_and_corruption(source):
    samples,root=source; bundle=root/'bundle'; encoder=FakeEncoder()
    (root/'a.wav').unlink()
    assert extract_embeddings(samples,bundle,root,encoder)['failures']==2
    assert load_embeddings(bundle)[2].shape==(0,512)
    sf.write(root/'a.wav',np.ones(100),48000)
    assert extract_embeddings(samples,bundle,root,encoder)['failures']==0
    (bundle/'audio.npy').write_bytes(b'corrupt')
    with pytest.raises(ValueError,match='hash'): load_embeddings(bundle)

def test_interrupt_and_corrupt_cache(source):
    samples,root=source; bundle=root/'bundle'
    class Interrupt(FakeEncoder):
        def audio(self,waveform): raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt): extract_embeddings(samples,bundle,root,Interrupt())
    assert extract_embeddings(samples,bundle,root,FakeEncoder())['complete']
    next((bundle/'cache').glob('*.npy')).write_bytes(b'bad')
    with pytest.raises(ValueError): extract_embeddings(samples,bundle,root,FakeEncoder())

def test_encoder_and_paths_reject(source):
    samples,root=source; bundle=root/'bundle'; encoder=FakeEncoder()
    extract_embeddings(samples,bundle,root,encoder)
    class Bad(FakeEncoder): tokenizer_fingerprint='bad'
    with pytest.raises(ValueError,match='tokenizer'): verify_query_encoder(bundle,Bad())
    (root/'a.wav').unlink()
    with pytest.raises(ValueError,match='missing result'): DenseIndex(bundle,root).search(encoder.text(['x'])[0])

def test_bounded_distinct_audio_resume(source):
    samples,root=source
    second=root/'b.wav'; sf.write(second,np.zeros(100),48000)
    samples[1]=sample(second,1,'bass')
    bundle=root/'bundle'
    assert extract_embeddings(samples,bundle,root,FakeEncoder(),max_new=1)==dict(complete=False,computed=1,cache_hits=0,failures=0)
    result=extract_embeddings(samples,bundle,root,FakeEncoder())
    assert result['computed']==1 and result['cache_hits']==1
    assert load_embeddings(bundle)[1].sample_ids==['fsld:2','fsld:1']
    sf.write(second,np.ones(100)*.5,48000)
    result=extract_embeddings(samples,bundle,root,FakeEncoder())
    assert result['failures']==1
    assert 'hash mismatch' in load_embeddings(bundle)[1].failures[0].reason

def test_stale_config_and_tampered_normalized_cache(source):
    samples,root=source; bundle=root/'bundle'
    extract_embeddings(samples,bundle,root,FakeEncoder())
    entry=next((bundle/'cache').glob('*.npy'))
    np.save(entry,np.eye(512,dtype=np.float32)[1:2])
    with pytest.raises(ValueError,match='corrupt cache'): extract_embeddings(samples,bundle,root,FakeEncoder())
    manifest=bundle/'audio.manifest.json'
    data=json.loads(manifest.read_text()); data['extraction_configuration']['fusion']=True
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError): load_embeddings(bundle)

def test_cosine_orders_distinct_vectors(source):
    samples,root=source
    second=root/'b.wav'; sf.write(second,np.zeros(100),48000)
    samples[1]=sample(second,1,'bass')
    class Distinct(FakeEncoder):
        calls=0
        def audio(self,waveform):
            self.calls+=1
            return np.eye(512,dtype=np.float32)[self.calls-1:self.calls]
    bundle=root/'bundle'; extract_embeddings(samples,bundle,root,Distinct())
    hits=DenseIndex(bundle,root).search(np.eye(512,dtype=np.float32)[1])
    assert [(h.sample_id,h.score) for h in hits]==[('fsld:1',1.0),('fsld:2',0.0)]
    assert DenseIndex(bundle,root).search(np.eye(512,dtype=np.float32)[1],candidate_ids=[])==[]
