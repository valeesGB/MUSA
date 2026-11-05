"""Independent numerical and full-ranking integration checks."""
import math
from types import SimpleNamespace
import pytest
from test_filters import sample
from musa.retrieval.contracts import Query
from musa.retrieval.lexical import BM25Index, tokenize
from musa.retrieval.fusion import rank_hybrid


def tagged(i, text, **kwargs):
    s = sample(i, **kwargs)
    s.memberships[0].text_tags = text
    return s


def test_tokens_and_exact_formula():
    assert tokenize('HIP-hop_120 Straße Café!') == ('hip','hop','120','strasse','café')
    index = BM25Index([tagged(1,'bass bass loop'),tagged(2,'loop'),tagged(3,'')])
    hit = index.search('BASS bass')[0]
    expected = math.log(1 + 2.5 / 1.5) * (2 * 2.2) / (2 + 1.2 * (.25 + .75 * 3 / (4 / 3)))
    assert hit.sample_id == 'fsld:1'
    assert hit.score == pytest.approx(expected, rel=1e-15)
    assert index.search('bass',candidate_ids=['fsld:1'])[0] == hit
    assert len(index.search('bass')) == 3


def test_zero_empty_catalog_selection_and_id_validation():
    samples = [tagged(2,''), tagged(10,'bass',catalog='full'),tagged(1,'')]
    index = BM25Index(samples)
    for text in ('', '!!!', 'unseen'):
        assert [(h.sample_id,h.score) for h in index.search(text)] == [('fsld:1',0),('fsld:2',0)]
    assert BM25Index([],catalog='full').search('x') == ()
    assert BM25Index(samples,catalog='full').search('bass')[0].score > 0
    with pytest.raises(ValueError,match='unknown'): index.search('x',candidate_ids=['fsld:10'])
    with pytest.raises(ValueError,match='duplicate'): index.search('x',candidate_ids=['fsld:1']*2)
    with pytest.raises(ValueError,match='duplicate'): BM25Index([samples[0]]*2)


class Dense:
    def __init__(self, samples, scores):
        self.samples = samples
        self.scores = scores
        self.calls = []
    def search(self, vector, *, top_k, candidate_ids):
        self.calls.append((top_k,tuple(candidate_ids)))
        return sorted([SimpleNamespace(sample_id=sid,score=self.scores[sid]) for sid in candidate_ids if sid in self.scores],key=lambda h:(-h.score,h.sample_id))[:top_k]


def test_full_filtered_fusion_formula_ties_repeatability():
    dense = Dense([tagged(2,'bass'),tagged(10,'bass'),tagged(1,'other'),tagged(3,'bass',role='drums')],
                  {'fsld:1':.9,'fsld:10':.8,'fsld:2':.7,'fsld:3':1.})
    q = Query(text='bass',role='bass',top_k=1)
    outcome = rank_hybrid(q,dense,query_vector=[1.])
    assert len(outcome.hits) == 3
    assert dense.calls == [(3,('fsld:1','fsld:10','fsld:2'))]
    assert outcome.filters.candidate_count == 4
    assert outcome.filters.diagnostics[0].failed == 1
    assert [h.sample_id for h in outcome.hits] == ['fsld:10','fsld:1','fsld:2']
    for h in outcome.hits:
        assert h.fused_score == 1/(60+h.dense_rank)+1/(60+h.bm25_rank)
    assert outcome == rank_hybrid(q,dense,query_vector=[1.])
    # Reciprocal opposing ranks tie exactly; IDs decide.
    dense = Dense([tagged(2,'x'),tagged(1,'x')],{'fsld:1':0.,'fsld:2':1.})
    hits = rank_hybrid(Query(text='absent'),dense,query_vector=[1.]).hits
    assert hits[0].fused_score == hits[1].fused_score
    assert [h.sample_id for h in hits] == ['fsld:1','fsld:2']
    assert all(h.bm25_score == 0 for h in hits)


def test_dense_ablation_text_free_empty_and_missing_embeddings():
    dense = Dense([tagged(2,'x'),tagged(1,'x')],{'fsld:1':0.,'fsld:2':1.})
    hits = rank_hybrid(Query(text='x'),dense,query_vector=[1.],use_bm25=False).hits
    assert [h.sample_id for h in hits] == ['fsld:2','fsld:1']
    assert all(h.bm25_score is h.fused_score is h.bm25_rank is None for h in hits)
    dense.calls.clear()
    hits = rank_hybrid(Query(role='bass'),dense).hits
    assert [h.sample_id for h in hits] == ['fsld:1','fsld:2']
    assert all(h.dense_score is h.bm25_score is h.fused_score is None for h in hits)
    assert dense.calls == []
    assert rank_hybrid(Query(text='x',role='drums'),dense).hits == ()
    with pytest.raises(ValueError,match='query_vector'): rank_hybrid(Query(text='x'),dense)
    dense.scores.pop('fsld:1')
    with pytest.raises(ValueError,match='cover every'): rank_hybrid(Query(text='x'),dense,query_vector=[1.])
