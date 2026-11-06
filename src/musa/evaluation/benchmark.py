"""Validate/fingerprint benchmark v1 and execute ablation projection/ranking."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from collections import Counter
from musa.retrieval.contracts import Query

CATEGORIES = {'role-only', 'semantic', 'BPM', 'key', 'acoustic', 'combined', 'impossible'}
FIELDS = {'role', 'bpm', 'key', 'lfer', 'spectral_centroid_hz', 'rms_mean'}
FILES = ('development.json', 'evaluation.json', 'configurations.json', 'protocol.md')


def validate(root: Path) -> dict:
    """Fail closed on invalid schemas, missing categories or split leakage."""
    seen_ids, seen_queries = set(), set()
    counts = {}
    for split in ('development', 'evaluation'):
        data = json.loads((root / f'{split}.json').read_text())
        if set(data) != {'version', 'split', 'queries'} or data['version'] != '1.0.0' or data['split'] != split:
            raise ValueError('invalid split header')
        categories = Counter()
        for row in data['queries']:
            if set(row) != {'id', 'category', 'query'} or row['category'] not in CATEGORIES:
                raise ValueError('invalid query record')
            q = Query.model_validate(row['query'])
            payload = q.model_dump(exclude_none=True)
            fingerprint = json.dumps(payload, sort_keys=True)
            if not isinstance(row['id'], str) or not row['id'].startswith(split + '-') or row['id'] in seen_ids or fingerprint in seen_queries:
                raise ValueError('duplicate query or split leakage')
            seen_ids.add(row['id']); seen_queries.add(fingerprint)
            active = FIELDS.intersection(payload)
            category = row['category']
            valid = {'role-only': active == {'role'} and not q.text,
                     'semantic': not active and bool(q.text),
                     'BPM': active == {'bpm'}, 'key': active == {'key'},
                     'acoustic': bool(active) and active <= {'lfer','spectral_centroid_hz','rms_mean'},
                     'combined': len(active) >= 2, 'impossible': bool(active)}[category]
            if not valid:
                raise ValueError('category/payload mismatch')
            categories[category] += 1
        if set(categories) != CATEGORIES or any(v != 2 for v in categories.values()):
            raise ValueError('require two queries per category')
        counts[split] = dict(sorted(categories.items()))
    config = json.loads((root/'configurations.json').read_text())
    expected = {'A':([], 'dense'), 'B':(sorted(FIELDS),'id'), 'C':(['bpm','key','role'],'rrf'), 'D':(sorted(FIELDS),'rrf'), 'D-no-BM25':(sorted(FIELDS),'dense')}
    if config.get('version') != '1.0.0' or config.get('rrf_constant') != 60 or set(config.get('configurations', {})) != set(expected):
        raise ValueError('invalid configurations')
    for name, (fields, ranking) in expected.items():
        c = config['configurations'][name]
        if set(c) != {'constraints','ranking'} or sorted(c['constraints']) != fields or c['ranking'] != ranking:
            raise ValueError('configuration differs from v1')
    return counts


def fingerprint(root: Path) -> dict:
    validate(root)
    hashes = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in FILES}
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return {'version':'1.0.0','files':hashes,'sha256':digest}


def verify_freeze(root: Path) -> dict:
    actual = fingerprint(root)
    if json.loads((root/'freeze.json').read_text()) != actual:
        raise ValueError('benchmark freeze mismatch')
    return actual


def project_query(query: Query, configuration: dict) -> dict:
    """Engine adapter input plus ignored constraints, preserving original query."""
    payload = query.model_dump(exclude_none=True)
    ignored = sorted((FIELDS & payload.keys()) - set(configuration['constraints']))
    return {'query': {k:v for k,v in payload.items() if k not in ignored}, 'ignored':ignored}


def rank_candidates(ids: list[str], configuration: dict, dense: dict[str,float] | None = None,
                    bm25: dict[str,float] | None = None, *, has_text: bool = True) -> list[str]:
    """Rank ALL prefiltered candidates; caller applies projected constraints first."""
    import math
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate candidates')
    mode = configuration['ranking'] if has_text else 'id'
    if mode == 'id':
        return sorted(ids)
    if mode not in {'dense','rrf'}:
        raise ValueError('unknown ranking')
    def ordered(scores):
        if scores is None or any(i not in scores or not math.isfinite(scores[i]) for i in ids):
            raise ValueError('missing/nonfinite branch scores')
        return sorted(ids,key=lambda i:(-scores[i],i))
    d = ordered(dense)
    if mode == 'dense':
        return d
    b = ordered(bm25)
    # Zero BM25 scores remain real scores; rank ties deterministically.
    scores = {i:0.0 for i in ids}
    for branch in (d,b):
        for rank,i in enumerate(branch,1):
            scores[i] += 1/(60+rank)
    return sorted(ids,key=lambda i:(-scores[i],i))


def slot_metrics(outcomes: list[dict], k: int) -> dict:
    """Aggregate one requested field, preserving unknown labels and failed queries.

    Each outcome: failed bool, returned int, passes int, eligible int,
    matches int. Counts refer only to its top-k prefix; eligible/matches refer
    to conservative human labels. Caller independently computes field matches.
    """
    if k not in (1,3,5):
        raise ValueError('k must be 1, 3 or 5')
    totals = dict(returned=0, passes=0, eligible=0, matches=0, failures=0, empty=0)
    for row in outcomes:
        if set(row) != {'failed','returned','passes','eligible','matches'} or type(row['failed']) is not bool:
            raise ValueError('invalid outcome schema')
        for field in ('returned','passes','eligible','matches'):
            if type(row[field]) is not int or not 0 <= row[field] <= k:
                raise ValueError('invalid count')
        if row['passes'] > row['returned'] or row['eligible'] > row['returned'] or row['matches'] > row['eligible']:
            raise ValueError('inconsistent counts')
        if row['failed'] and any(row[f] for f in ('returned','passes','eligible','matches')):
            raise ValueError('failed outcomes must discard partial results')
        for field in ('returned','passes','eligible','matches'):
            totals[field] += row[field]
        totals['failures'] += int(row['failed'])
        totals['empty'] += int(not row['failed'] and row['returned'] == 0)
    n = len(outcomes); slots = n*k
    def ratio(a,b):
        return a/b if b else None
    return {**totals,'queries':n,'slots':slots,
            'slot_compliance':ratio(totals['passes'],slots),
            'returned_compliance':ratio(totals['passes'],totals['returned']),
            'annotation_lower_bound':ratio(totals['matches'],slots),
            'annotation_agreement':ratio(totals['matches'],totals['eligible']),
            'eligibility_coverage':ratio(totals['eligible'],slots),
            'slot_coverage':ratio(totals['returned'],slots),
            'failure_rate':ratio(totals['failures'],n), 'empty_rate':ratio(totals['empty'],n),
            'query_coverage':ratio(n-totals['failures']-totals['empty'],n)}


def latency_summary(milliseconds: list[float]) -> dict:
    """Successful samples only; caller must separately retain failures."""
    import math
    import statistics
    if any(not math.isfinite(x) or x < 0 for x in milliseconds):
        raise ValueError('invalid latency')
    ordered = sorted(milliseconds)
    return {'n':len(ordered), 'median_ms':statistics.median(ordered) if ordered else None,
            'p95_ms':ordered[math.ceil(.95*len(ordered))-1] if ordered else None}
