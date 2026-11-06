"""Exact, catalog-specific BM25 over existing text_tags; no candidate truncation."""
from collections import Counter
from dataclasses import dataclass
import math
import re
from .contracts import Sample

CONFIGURATION = {'version': 'bm25-v1', 'field': 'text_tags',
                 'tokenizer': 'unicode-casefold-alphanumeric-v1',
                 'k1': 1.2, 'b': 0.75, 'query_terms': 'unique',
                 'statistics': 'full-selected-catalog', 'empty_documents': 'included'}


def tokenize(text: str) -> tuple[str, ...]:
    """Unicode casefold, then maximal Unicode alphanumeric runs (no underscore)."""
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    return tuple(re.findall(r'[^\W_]+', text.casefold(), flags=re.UNICODE))


@dataclass(frozen=True)
class LexicalHit:
    sample_id: str
    score: float


class BM25Index:
    def __init__(self, samples, *, catalog='proxy'):
        if catalog not in ('proxy', 'full'):
            raise ValueError('catalog must be proxy or full')
        self.catalog = catalog
        documents = {}
        seen = set()
        for raw in samples:
            sample = Sample.model_validate(raw.model_dump())
            if sample.sample_id in seen:
                raise ValueError(f'duplicate sample ID: {sample.sample_id}')
            seen.add(sample.sample_id)
            labels = next((m for m in sample.memberships if m.catalog == catalog), None)
            if labels is not None:
                documents[sample.sample_id] = Counter(tokenize(labels.text_tags))
        self._documents = documents
        self._lengths = {sid: sum(d.values()) for sid, d in documents.items()}
        self._average = sum(self._lengths.values()) / len(documents) if documents else 0.
        self._frequency = Counter(t for d in documents.values() for t in d)
        self.sample_ids = tuple(sorted(documents))

    def search(self, text, *, candidate_ids=None):
        """Score every requested ID, including zeros. Statistics never refit filters."""
        terms = sorted(set(tokenize(text)))
        ids = self.sample_ids if candidate_ids is None else tuple(candidate_ids)
        if len(set(ids)) != len(ids):
            raise ValueError('duplicate candidate IDs')
        if set(ids) - self._documents.keys():
            raise ValueError('unknown candidate IDs')
        hits = []
        for sid in ids:
            document = self._documents[sid]
            score = 0.
            for term in terms:
                tf = document[term]
                if tf:
                    df = self._frequency[term]
                    idf = math.log1p((len(self._documents) - df + .5) / (df + .5))
                    score += idf * tf * 2.2 / (tf + 1.2 * (.25 + .75 * self._lengths[sid] / self._average))
            hits.append(LexicalHit(sid, score))
        return tuple(sorted(hits, key=lambda h: (-h.score, h.sample_id)))
