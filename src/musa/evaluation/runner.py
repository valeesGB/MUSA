"""Frozen benchmark execution and independent original-request accounting."""
from __future__ import annotations
import json
from pathlib import Path
from musa.retrieval.contracts import Query, Response, resolve_path
from .benchmark import FIELDS, project_query, slot_metrics, latency_summary


def execution(original, configuration, name):
    projected = project_query(original, configuration)
    payload = projected['query'].copy()
    if name == 'B':
        payload.pop('text', None)
    projected['query'] = payload
    query = Query.model_validate(payload) if any(payload.get(f) is not None for f in FIELDS | {'text'}) else None
    return projected, query


def retrieve(engine, original, configuration, name, vector=None):
    """Empty projected requests are internal ID baselines, never user Queries."""
    projected, query = execution(original, configuration, name)
    if query is None:
        ids = sorted(s.sample_id for s in engine.dense_index.samples
                     if any(m.catalog == engine.catalog for m in s.memberships))[:original.top_k]
        for sample in engine.dense_index.samples:
            if sample.sample_id in ids:
                member=next(m for m in sample.memberships if m.catalog==engine.catalog)
                if not resolve_path(engine.dense_index.audio_root,member.audio_path).is_file():
                    raise ValueError(f'missing result audio: {member.audio_path}')
        response = None
    else:
        response = engine.retrieve(query, query_vector=vector, use_bm25=name in ('C','D'))
        response = Response.model_validate(response.model_dump())
        ids = [r.sample_id for r in response.results]
    known = {s.sample_id for s in engine.dense_index.samples}
    if len(ids) != len(set(ids)) or len(ids) > original.top_k or not set(ids) <= known:
        raise ValueError('invalid result identity/count')
    return dict(original_query=original.model_dump(mode='json'), execution_query=projected['query'],
                ignored_constraints=projected['ignored'], configuration=name, ids=ids,
                response=response.model_dump(mode='json') if response else None)


def observe(query, field, labels, descriptor, *, annotated_only=False):
    """Recompute matches from artifacts, without trusting response diagnostics."""
    if field in ('role','key'):
        value = getattr(labels, field)
    elif field == 'bpm':
        value = labels.bpm
        if value is None and not annotated_only and descriptor:
            value = descriptor.estimated_bpm.value
    else:
        value = getattr(descriptor,field).value if descriptor else None
    if value is None:
        return 'missing'
    requested = getattr(query,field)
    if field in ('role','key'):
        passed = value == requested
    elif field == 'bpm':
        passed = requested.matching_multiplier(value) is not None
    else:
        passed = (requested.lower is None or value >= requested.lower) and (requested.upper is None or value <= requested.upper)
    return 'passed' if passed else 'failed'


def measurements(outcome, samples, descriptors, catalog, k, annotation_counts=None):
    query = Query.model_validate(outcome['original_query'])
    requested = sorted(f for f in FIELDS if getattr(query,f) is not None)
    failed = outcome.get('error') is not None
    ids = [] if failed else outcome['ids'][:k]
    fields = {}
    statuses = {sid:[] for sid in ids}
    for field in requested:
        passes = eligible = matches = missing = rejected = single = multi = 0
        for sid in ids:
            labels = next(m for m in samples[sid].memberships if m.catalog == catalog)
            descriptor = descriptors.get(sid)
            status = observe(query, field, labels, descriptor, annotated_only=field == 'bpm' and outcome['configuration']=='C')
            statuses[sid].append(status)
            passes += status == 'passed'; missing += status == 'missing'; rejected += status == 'failed'
            if field in ('role','bpm','key') and labels.labels[field].evaluation_eligible is True:
                eligible += 1
                count = (annotation_counts or {}).get((sid,field))
                single += count == 1
                multi += count is not None and count > 1
                matches += observe(query,field,labels,None,annotated_only=True)=='passed'
        fields[field] = dict(failed=failed, returned=len(ids), passes=passes, eligible=eligible,matches=matches,
                             missing=missing, rejected=rejected, single_annotator=single,multi_annotator=multi)
    if requested:
        fields['joint'] = dict(failed=failed, returned=len(ids),passes=sum(all(s=='passed' for s in v) for v in statuses.values()),
                               eligible=0,matches=0,missing=sum('missing' in v for v in statuses.values()),
                               rejected=sum('failed' in v for v in statuses.values()))
    return fields


def aggregate(outcomes, samples, descriptors, catalog, annotation_counts=None):
    report = {}
    for name in sorted({o['configuration'] for o in outcomes}):
        report[name] = {}
        for stratum in ('all','ordinary','impossible'):
            rows = [o for o in outcomes if o['configuration']==name and (stratum=='all' or (o['category']=='impossible')==(stratum=='impossible'))]
            strata = {}
            for k in (1,3,5):
                field_rows = {}
                for row in rows:
                    for field,value in measurements(row,samples,descriptors,catalog,k,annotation_counts).items():
                        field_rows.setdefault(field,[]).append(value)
                metric = {}
                for field,values in field_rows.items():
                    metric[field] = slot_metrics([{key:v[key] for key in ('failed','returned','passes','eligible','matches')} for v in values],k)
                    metric[field].update(eligible_single_annotator=sum(v.get('single_annotator',0) for v in values), eligible_multi_annotator=sum(v.get('multi_annotator',0) for v in values),missing_values=sum(v['missing'] for v in values),failed_values=sum(v['rejected'] for v in values))
                    if field not in ('role','bpm','key'):
                        for key in ('annotation_lower_bound','annotation_agreement','eligibility_coverage'):
                            metric[field][key] = None
                for field in metric:
                    category_means=[]
                    for category in sorted({r['category'] for r in rows}):
                        values=[measurements(r,samples,descriptors,catalog,k,annotation_counts).get(field) for r in rows if r['category']==category]
                        values=[v for v in values if v is not None]
                        if values:
                            category_means.append(sum(v['passes']/k for v in values)/len(values))
                    metric[field]['category_macro_slot_compliance']=sum(category_means)/len(category_means) if category_means else None
                    metric[field]['category_count']=len(category_means)
                    metric[field]['query_macro_slot_compliance']=metric[field]['slot_compliance']
                coverage = slot_metrics([dict(failed=o.get('error') is not None,returned=0 if o.get('error') else len(o['ids'][:k]),passes=0,eligible=0,matches=0) for o in rows],k)
                strata[str(k)] = dict(fields=metric,coverage={key:coverage[key] for key in ('returned','queries','slots','failures','empty','slot_coverage','query_coverage','failure_rate','empty_rate')})
            report[name][stratum] = strata
    return report
