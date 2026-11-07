import json
from pathlib import Path
root=Path('docs/experiments/artifacts/figma-retrieval-v1')
b=json.loads((root/'comparison.json').read_text());s=b['summary']
lines=['# FIGMA versus A/B/D: exploratory MOSS relevance','',f"Status: **{s['status']}**. Preference: **{', '.join(s['preference']) or 'inconclusive'}**.",'','Fresh labels for all systems under union split ownership; original A/B/D evidence is unchanged. Model-derived semantic labels, not human accuracy or exact BPM/key compliance.','', '| System | Strong / 50 | Partial | No match | Insufficient | Unassessed | Assessed | Strong / assessed |','| --- | --- | --- | --- | --- | --- | --- | --- |']
for system,c in s['aggregate']['totals'].items():
 a=s['conditional'][system];rate=a['strong_assessed_rate'];lines.append(f"| {system} | {c.get('strong_match',0)}/50 | {c.get('partial_match',0)} | {c.get('no_match',0)} | {c.get('insufficient_evidence',0)} | {c.get('unassessed',0)} | {a['assessed']} | {rate:.3f} |")
lines+=['','Preference: total strong-match yield, then partial-match yield; exact ties retained. Unassessed slots remain in the denominator. Unequal coverage affects yield.','','| Query | A strong/partial/assessed | B strong/partial/assessed | D strong/partial/assessed | FIGMA strong/partial/assessed | Preferred |','| --- | --- | --- | --- | --- | --- |']
for q,v in s['aggregate']['per_query'].items():
 cells=[]
 for system,c in v['counts'].items():cells.append(f"{c.get('strong_match',0)}/{c.get('partial_match',0)}/{5-c.get('unassessed',0)}")
 lines.append('| '+q+' | '+' | '.join(cells)+' | '+', '.join(v['winners'])+' |')
lines+=['','| System | Ready | Empty | Input limit | Split overlap | Missing/corrupt |','| --- | --- | --- | --- | --- | --- |']
for system,c in s['aggregate']['totals'].items():lines.append(f"| {system} | {c.get('source_ready',0)} | {c.get('source_empty',0)} | {c.get('source_input_limit',0)} | {c.get('source_withheld_split_overlap',0)} | {c.get('source_missing_audio',0)+c.get('source_corrupt_audio',0)} |")
lines+=['',f"Cross-device consistency: {s['cross_device'][0]}/10 (required >=9). Fresh valid labels including controls: {s['fresh_labels']}; reused labels: 0. Missing {len(s['missing'])}; failed {len(s['failed'])}.",'','| Device | Generations | Generation seconds | Load seconds | Format seconds | Input tokens | Output tokens | Peak VRAM bytes |','| --- | --- | --- | --- | --- | --- | --- | --- |']
for device,r in s['per_device'].items():lines.append(f"| {device} | {r.get('provider_attempts',0)} | {r.get('generation_seconds',0):.3f} | {r.get('load_seconds',0):.3f} | {r.get('format_setup_seconds',0):.3f} | {r.get('input_tokens',0)} | {r.get('output_tokens',0)} | {r.get('peak_vram_bytes',0)} |")
lines+=['','Device times are aggregate work; deployment wall time is recorded separately. API charge zero; hardware/electricity costs unmeasured. Prior MOSS diagnostic failures remain unchanged. No final inference or human data; TASK-021 remains gated.','']
(root/'summary.md').write_text('\n'.join(lines))
