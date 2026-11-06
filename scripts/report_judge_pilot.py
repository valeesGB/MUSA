#!/usr/bin/env python3
"""Render exact gate, coverage and resource tables from sanitized pilot bundles."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.study import verify_seal

METRICS = [
 ('rated_semantic_fraction_at_least','Semantic coverage'),
 ('permanent_error_fraction_at_most','Terminal ordinary errors'),
 ('semantic_repeat_absolute_difference_at_most_1_fraction_at_least','Repeat difference <=1'),
 ('order_consistency_fraction_at_least','Order consistency'),
 ('identity_tie_fraction_at_least','Identity ties'),
 ('real_over_silence_fraction_at_least','Real over silence'),
 ('silence_correct_fraction_at_least','Silence'),
 ('corrupt_input_success_fraction','Corruption'),
 ('leakage_success_fraction','Leakage'),
 ('caption_verbosity_tie_fraction_at_least','Caption verbosity ties'),
]


def report(paths):
    bundles=[]
    for path in paths:
        bundle=json.loads(path.read_text())
        verify_seal(bundle)
        bundles.append((path.stem,bundle))
    out=['# Frozen pilot results','',
         'Recorded observations. Pending runs are not measured no-go decisions; their counters include unavailable requests.',
         '','| Gate | Threshold | '+' | '.join(n for n,_ in bundles)+' |',
         '| --- | --- | '+' | '.join('---' for _ in bundles)+' |']
    for key,label in METRICS:
        cells=[]
        threshold=None
        for _,b in bundles:
            m=b['summary']['metrics'][key]
            if m.get('result')=='not_applicable':
                cells.append('N/A')
            else:
                threshold=m['comparison']+' '+str(m['threshold'])
                cells.append(f"{m['numerator']}/{m['denominator']} ({'pass' if m['passed'] else 'fail'})")
        out.append('| '+label+' | '+(threshold or 'N/A')+' | '+' | '.join(cells)+' |')
    out+=['','Each plan contains ten repeat units and ten distinct order pairs (minimum ten each), with two presentations per unit/pair. Repeat first presentations are ordinary ratings. All plans use 42 eligible units over five pilot queries.','',
          '| Configuration | Decision | Scheduled generations | Saved terminal manifests | Errors | Abstentions | Unsupported dimensions | Missing |',
          '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for n,b in bundles:
        s=b['summary']; terminal=sum(m['state'] in ('complete','failed') for m in b['manifests'].values())
        out.append(f"| {n} | {s['decision']} | {s['scheduled_requests']} | {terminal} | {s['errors']} | {s['abstentions']} | {s['unsupported_dimensions']} | {len(s['missing'])} |")
    out+=['','Errors/abstentions count terminal judgments over all presentations; unsupported counts candidate/dimension opportunities. Twenty leakage checks and two corruption fixtures are additional pre-provider checks per configuration.','',
          '| Configuration | Known provider attempts | Unknown interrupted attempts | Adapter seconds excluding model load | Model load seconds | Observed input tokens | Observed output tokens | API charge |',
          '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for n,b in bundles:
        s=b['summary']; tokens=s['token_usage']
        unknown=sum(a['usage'].get('provider_attempted') is None for m in b['manifests'].values() for a in m['attempts'])
        ins=tokens.get('input_tokens',tokens.get('promptTokenCount',0))
        outs=tokens.get('output_tokens',tokens.get('candidatesTokenCount',0))
        cost='null' if s['monetary_cost'] is None else str(s['monetary_cost'])
        out.append(f"| {n} | {s['provider_attempts']} | {unknown} | {s['latency_seconds']:.3f} | {s['model_load_seconds']:.3f} | {ins} | {outs} | {cost} |")
    out+=['','Latency excludes input validation and pacing waits; it includes adapter work and format setup. Loading is reported separately. API charge excludes unmeasured hardware/electricity. Hosted monetary cost is unknown without a receipt; token sums include only reported usage, and attempts without usage remain unknown. Complete provider usage fields remain in the bundles.','']
    for n,b in bundles:
        c=b['summary']['caption_generation']
        if c['records']:
            out.append(f"Independent captioner for {n}: {c['records']} records, {c['failed']} failures, {c['input_tokens']} input / {c['output_tokens']} output tokens, {c['generation_seconds']:.3f} generation seconds plus {c['model_load_seconds']:.3f} load seconds, API charge {c['monetary_cost']}. Caption generation is additional to the text judge row.")
            out.append('')
    coverage=bundles[0][1]['summary']['coverage']
    assert all(b['summary']['coverage']==coverage for _,b in bundles)
    out+=['| System | Ready ranked slots | Empty | Over limit | Split overlap withheld | Total |',
          '| --- | --- | --- | --- | --- | --- |']
    for system,counts in sorted(coverage.items()):
        out.append(f"| {system} | {counts.get('ready',0)} | {counts.get('empty',0)} | {counts.get('input_limit',0)} | {counts.get('withheld_split_overlap',0)} | {sum(counts.values())} |")
    out+=['','All 75 ranked slots remain accounted for; 44 ready memberships deduplicate to 42 query/audio units. No retrieval setting or split policy changed.','']
    for n,b in bundles:
        s=b['summary']
        errors=Counter(m['attempts'][-1]['error']['code'] for m in b['manifests'].values() if m['state']=='failed')
        versions=Counter(str(a['usage'].get('returned_model_version') or 'unknown') for m in b['manifests'].values() for a in m['attempts'] if a['usage'].get('http_status')==200)
        out += [f'## {n}', '',f"Exact original configuration SHA-256: `{s['config_sha256']}`.",
                f"Original plan SHA-256: `{s['plan_sha256']}`.",
                f"Protocol SHA-256: `{s['protocol_sha256']}`.",
                f"Pool identity: `{s['pool_sha256']}`."]
        if s['captioner_signature']: out.append(f"Captioner signature: `{s['captioner_signature']}`.")
        out+=['',f'Terminal error codes: `{json.dumps(dict(errors),sort_keys=True)}`.']
        if versions:out.append(f'Reported model versions on HTTP 200: `{json.dumps(dict(versions),sort_keys=True)}`.')
        out+=['',f"[Sanitized evidence]({n}.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.",'']
    out+=['Zero usable human observations. Human agreement is null. The excluded first-try session was not read; no new human data or final inference was collected.','']
    return '\n'.join(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundles',type=Path,nargs='+')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(report(a.bundles))
