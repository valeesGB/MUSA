"""Assemble and replay RM-004 evidence without audio inference."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import platform
import subprocess
from statistics import mean
import sys
import time

import numpy as np

from scripts.automatic_controls_v1 import write_rows
from scripts.automatic_technical_v1 import RELEASE_CHECKSUMS, digest, json_text

REASONS = {
    'perceived_role': 'Additive templates encode recipe intent only.',
    'perceived_timbre': 'Harmonic weights are recipe tags without perceptual labels.',
    'mixture_audibility': 'Stem gains establish a mixture recipe only.',
    'generated_musical_accuracy': 'No independent generated-domain musical references.',
    'external_domain': 'External corpora excluded by the frozen protocol.',
    'assessor_agreement': 'No additional assessor was authorized.',
}


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def key(row):
    return (row['id'], row['field'], row['method_sha256'], row['variant'], row['text_set'] or '')


def generated(release, technical):
    package = json.loads((release / 'report.json').read_bytes())
    by_id = {row['id']: row for row in technical if row['split'] == 'generated' and row['field'] == 'technical'}
    for item in package['attempts']:
        row = by_id[item['sample_id']]
        if item['audio_sha256'] != row['original_audio_sha256']:
            raise ValueError('saved evidence SHA join mismatch')
        basis = dict(run_id=row['run_id'], id=row['id'], split='generated', group=row['group'],
                     condition=row['condition'], variant='original', text_set='saved',
                     original_audio_sha256=row['original_audio_sha256'],
                     observed_audio_sha256=row['observed_audio_sha256'])
        for f, field in (('duration', 'duration'), ('bpm', 'tempo'), ('role', 'role'), ('timbre', 'timbre')):
            evidence = item['coherence'][f]
            status = evidence['status']
            values = None
            if status == 'available':
                comparison = evidence['comparisons'][0] if f in ('bpm', 'role') else evidence
                values = dict(comparison)
                if f == 'bpm':
                    values['estimated_bpm'] = comparison['direct']['observed']
                    values['absolute_error'] = comparison['direct']['absolute']
                    values['signed_error'] = comparison['direct']['signed']
                if f == 'duration':
                    duration = row['observations']['duration_seconds'] if row['observations'] else None
                    if duration is None or comparison['observed'] != duration:
                        status = 'conflicting' if duration is not None else 'unavailable'
                        values = None
                    else:
                        values['absolute_error'] = comparison['absolute']
                        values['signed_error'] = comparison['signed']
                        values['exact_format'] = True
            yield dict(**basis, field=field, state=status,
                       reason=None if status == 'available' else 'Saved comparison or format evidence unavailable.',
                       method_sha256=digest(b'RM-003 checksummed coherence evidence'),
                       reference_basis='prompt intent; no independent musical truth',
                       reference_value=item['labels'][{'duration':'duration_seconds','bpm':'bpm',
                                                       'role':'role','timbre':'timbre'}[f]],
                       observations=values)


def validate(controls, rows):
    control_ids = {r['id']: r for r in controls}
    if len(control_ids) != 236 or len({key(r) for r in rows}) != len(rows):
        raise ValueError('control count or observation key uniqueness mismatch')
    expected = {'duration': 236, 'tempo': 444, 'technical': 22}
    actual = Counter(r['field'] for r in rows if r['split'] != 'generated')
    if any(actual[f] != count for f, count in expected.items()):
        raise ValueError(f'control coverage mismatch: {actual}')
    # Validate the full CLAP matrix from the frozen schedule, including unavailable rows.
    from scripts.automatic_clap_v1 import schedule, text_sets
    sets, _ = text_sets()
    planned = {(c['id'], variant, text) for c, tests in schedule(controls, sets)
               for text in tests for variant in
               (('original', 'gain-half', 'reversed') if c['kind'] == 'instrument' else ('original',))}
    actual_clap = {(r['id'], r['variant'], r['text_set']) for r in rows
                   if r['split'] != 'generated' and r['field'] in ('role', 'timbre')}
    if actual_clap != planned:
        raise ValueError('CLAP coverage mismatch')
    generated_ids = defaultdict(set)
    for row in rows:
        if row['split'] == 'generated':
            generated_ids[row['field']].add(row['id'])
            continue
        control = control_ids[row['id']]
        if (row['original_audio_sha256'], row['split'], row['group']) != (
                control['audio_sha256'], control['split'], control['group']):
            raise ValueError('control digest/split/group join mismatch')
        if row['variant'] in ('original', 'prior-80', 'prior-140') and (
                row['observed_audio_sha256'] != row['original_audio_sha256']):
            raise ValueError('original observation audio mismatch')
    if not generated_ids or any(len(ids) != 192 for ids in generated_ids.values()):
        raise ValueError('generated coverage mismatch')


def numeric(row):
    values = row['observations'] or {}
    flags = ('match', 'exact_format', 'direct', 'half', 'double', 'metrical', 'octave',
             'all_zero', 'quiet', 'saturation', 'potential_cancellation', 'boundary_flag',
             'top_changed', 'rank_changed')
    scalars = ('seconds', 'duration_seconds', 'signed_error', 'absolute_error', 'estimated_bpm',
               'maximum_endpoint_jump', 'beat_distance', 'rank', 'margin', 'change', 'rank_change',
               'margin_change')
    result = {name: float(values[name]) for name in (*flags, *scalars)
              if isinstance(values.get(name), (int, float))}
    rankings = values.get('rankings', {})
    for name in ('rank', 'margin', 'in_top', 'unique_top'):
        if rankings:
            result[name] = mean(v[name] for v in rankings.values())
    return result


def metric_summary(records, scope):
    groups = sorted({str(r['group']) for r in records})
    index = {g: i for i, g in enumerate(groups)}
    group_idx = np.array([index[str(r['group'])] for r in records])
    values = [numeric(r) for r in records]
    names = sorted(set().union(*values))
    names.append('availability')
    draws = None
    if scope != 'generated' and len(groups) >= 5:
        rng = np.random.Generator(np.random.PCG64(4110))
        sampled = rng.integers(0, len(groups), size=(2000, len(groups)))
        weights = (sampled[:, :, None] == np.arange(len(groups))).sum(axis=1)
        draws = weights[:, group_idx]
    output = {}
    for name in names:
        data = np.array([float(r['state'] == 'available') if name == 'availability' else x.get(name, np.nan)
                         for r, x in zip(records, values)])
        present = np.isfinite(data)
        d = data[present]
        if not len(d):
            continue
        stats = dict(available=len(d), mean=float(np.mean(d)), median=float(np.median(d)),
                     minimum=float(d.min()), maximum=float(d.max()))
        flag = name in ('match', 'exact_format', 'direct', 'half', 'double', 'metrical', 'octave',
                        'all_zero', 'quiet', 'saturation', 'potential_cancellation', 'boundary_flag',
                        'top_changed', 'rank_changed', 'in_top', 'unique_top', 'availability')
        if flag:
            stats.update(count=float(d.sum()), rate_over_planned=float(d.sum()/len(records)))
            if records[0]['field'] == 'tempo' and name in ('direct','half','double','metrical','octave'):
                eligible = sum(r['reference_value'] is not None for r in records)
                stats['rate_over_eligible'] = float(d.sum()/eligible) if eligible else None
        if draws is None:
            reason = 'Fixed generated cohort.' if scope == 'generated' else 'Fewer than five independent groups.'
            stats['interval'] = dict(reason=reason)
        else:
            w = draws[:, present]
            totals = w.sum(axis=1)
            if np.any(totals == 0) or len(set(group_idx[present])) < 5:
                stats['interval'] = dict(reason='Undefined replicates or fewer than five available groups.')
            else:
                means = (w @ d) / totals
                order = np.argsort(d)
                cumulative = np.cumsum(w[:, order], axis=1)
                low = (cumulative <= ((totals - 1) // 2)[:, None]).sum(axis=1)
                high = (cumulative <= (totals // 2)[:, None]).sum(axis=1)
                medians = (d[order[low]] + d[order[high]]) / 2
                q = [.025, .975]
                stats['interval'] = dict(mean=np.quantile(means, q).tolist(),
                                         median=np.quantile(medians, q).tolist(),
                                         draws=2000, seed=4110, level=.95, unit='whole group')
        stats['unit'] = (
            'seconds' if name in ('seconds', 'duration_seconds') else
            'beats' if name == 'beat_distance' else
            'BPM' if name == 'estimated_bpm' or
            (records[0]['field'] == 'tempo' and name in ('signed_error', 'absolute_error')) else
            'seconds' if records[0]['field'] == 'duration' and name in ('signed_error', 'absolute_error') else
            'normalized amplitude' if name == 'maximum_endpoint_jump' else
            'cosine similarity' if name == 'margin' else 'rank' if name == 'rank' else 'fraction')
        output[name] = stats
    return output


def paired(rows):
    controls = {}
    generated = {}
    result = []
    for row in rows:
        if row['split'] == 'generated':
            c = row['condition']
            generated[row['field'], *row['group'], c['seed'], c['template']] = row
        else:
            controls[row['id'], row['field'], row['variant'], row['text_set']] = row
    for row in rows:
        field, ident, variant, text = row['field'], row['id'], row['variant'], row['text_set']
        comparisons = []
        if row['split'] == 'generated':
            seed = row['condition']['seed']
            if row['condition']['template'] == 'B' and field in ('duration', 'tempo', 'role', 'timbre', 'technical'):
                left = generated[field, *row['group'], seed, 'A']
                comparisons.append(('B-minus-A', left))
        else:
            if variant != 'original':
                comparisons.append((variant + '-minus-original', controls[ident, field, 'original', text]))
            if text and ('paraphrase' in text or 'expanded' in text):
                base_text = text.replace('-paraphrase', '').replace('-expanded', '')
                name = variant + ':' + text + '-minus-' + base_text
                comparisons.append((name, controls[ident, field, variant, base_text]))
        for name, left in comparisons:
            value = None
            if row['state'] == left['state'] == 'available':
                a, b = numeric(left), numeric(row)
                change_fields = ('estimated_bpm', 'absolute_error', 'rank', 'margin',
                                 'maximum_endpoint_jump', 'beat_distance')
                value = {f: b[f] - a[f] for f in change_fields if f in a and f in b}
                x, y = left['observations'], row['observations']
                if 'top' in x and 'top' in y:
                    value['top_changed'] = x['top'] != y['top']
                    value['changes_by_target'] = {
                        target: {metric: y['rankings'][target][metric] - v[metric]
                                 for metric in ('rank', 'margin')}
                        for target, v in x['rankings'].items() if target in y['rankings']
                    }
                    value['rank_changed'] = any(v['rank'] != 0 for v in value['changes_by_target'].values())
            result.append(dict(row, variant=name, pair_id=left['id'],
                               pair_audio_sha256=left['observed_audio_sha256'], observations=value,
                               state='available' if value is not None else 'unavailable',
                               reason=None if value is not None else 'Incomplete pair.'))
    return sorted(result, key=key)


def summarize(rows, pairs):
    strata = defaultdict(list)
    for category, members in (('observations', rows), ('paired', pairs)):
        for row in members:
            base = (category, row['field'], row['split'], row.get('kind', 'generated'),
                    row['variant'], row['text_set'] or '')
            strata[(*base, 'all', 'all')].append(row)
            if row['split'] == 'generated':
                c = row['condition']
                strata[(*base, 'musical_condition', json_text(row['group']).strip())].append(row)
                strata[(*base, 'four_seed_group', json_text([*row['group'], c['template']]).strip())].append(row)
            for name, value in row['condition'].items():
                if value is not None and name in (
                        'role', 'timbre', 'bpm', 'case', 'collection', 'template', 'seed', 'seconds', 'nominal_bpm'):
                    strata[(*base, name, str(value))].append(row)
            if row['split'] != 'generated' and 'rate' in row['condition']:
                strata[(*base, 'rate', str(row['condition']['rate']))].append(row)
            elif row['field'] == 'duration' and row['split'] != 'generated':
                strata[(*base, 'rate', str(row['reference_value']['rate']))].append(row)
    result = []
    for (category, field, scope, kind, variant, text, axis, value), members in sorted(strata.items()):
        reason_counts = dict(Counter(r['reason'] for r in members if r['reason']))
        available = sum(r['state'] == 'available' for r in members)
        states = dict(Counter(r['state'] for r in members))
        reference = scope != 'generated' and category == 'observations' and field in ('duration', 'tempo')
        supported = reference and all(r['reference_value'] is not None for r in members)
        disposition = ('supported' if supported else 'limited') if available else (
            'unsupported' if 'unsupported' in states else
            'not_requested' if 'not_requested' in states else 'inconclusive')
        confusion = defaultdict(Counter)
        for r in members:
            if category != 'observations' or field not in ('role', 'timbre') or kind != 'instrument':
                break
            if r['state'] == 'available':
                item = r['observations']
                confusion[r['reference_value'][0]][item['top'][0] if len(item['top']) == 1 else 'exact_tie'] += 1
        result.append(dict(category=category, field=field, scope=scope, kind=kind, variant=variant,
                           text_set=text or None, stratum={axis:value}, planned=len(members),
                           eligible=sum(r['reference_value'] is not None or not reference
                                        for r in members if r['state'] not in ('unsupported','not_requested')),
                           available=available, states=states, reasons=reason_counts,
                           rationale=('Exact construction reference within the procedural domain.'
                                      if supported else 'Descriptive scores or diagnostics within the stated scope.'),

                           groups=len({str(r['group']) for r in members}), disposition=disposition,
                           metrics=metric_summary(members, scope), confusion=dict(confusion)))
    return dict(schema_version='musa-automatic-evaluation-summary-1', results=result,
                dispositions=REASONS, generated_uncertainty='fixed cohort only')


def build(args):
    start, elapsed = time.process_time(), time.monotonic()
    release, output = args.release.resolve(), args.output.resolve()
    if any(path.is_relative_to(root) for path, root in ((output, release), (release, output))):
        raise ValueError('release and evidence output must be disjoint')
    if digest((release / 'checksums.json').read_bytes()) != RELEASE_CHECKSUMS:
        raise ValueError('unexpected release checksum manifest')
    controls = read_rows(args.controls / 'controls.jsonl')
    for row in controls:
        if digest((args.controls / row['path']).read_bytes()) != row['audio_sha256']:
            raise ValueError(f"changed control audio: {row['id']}")
    subprocess.run(['sha256sum', '-c', 'checksums.sha256'], cwd=args.technical, check=True)
    technical = read_rows(args.technical / 'observations.jsonl')
    stage_paths = sorted(args.stage.glob('*.jsonl'))
    rows = sorted([*technical, *generated(release, technical),
                   *(row for path in stage_paths for row in read_rows(path))], key=key)
    formats = {r['id']: r['format'] for r in controls}
    for row in rows:
        if row['split'] != 'generated':
            row['condition'] = dict(row['condition'], rate=formats[row['id']]['rate'])
    validate(controls, rows)
    pairs = paired(rows)
    summary = summarize(rows, pairs)
    output.mkdir(parents=True, exist_ok=False)
    write_rows(output/'controls.jsonl', controls)
    write_rows(output/'observations.jsonl', rows)
    write_rows(output/'pairs.jsonl', pairs)
    (output/'summary.json').write_text(json_text(summary), encoding='utf-8')
    checksummed = Path('benchmarks/generated-v1/automatic-evaluation-v1.sha256')
    amendment = Path('benchmarks/generated-v1/automatic-evaluation-shared-controls-v1.sha256')
    import importlib.metadata as metadata
    import soundfile
    manifest = dict(
        schema_version='musa-automatic-evaluation-run-1',
        protocol_sha256=digest(checksummed.read_bytes()), amendment_sha256=digest(amendment.read_bytes()),
        release_sha256=RELEASE_CHECKSUMS, command=sys.argv,
        assets={
            'checkpoint_sha256': 'fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd',
            'lock_sha256': digest(Path('requirements/clap.lock').read_bytes()),
            'control_manifest_sha256': digest((args.controls/'controls.jsonl').read_bytes()),
            'technical_stage_checksums_sha256': digest((args.technical/'checksums.sha256').read_bytes()),
        },
        commands=[line for line in args.commands.read_text().splitlines() if line.strip()],
        revision=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
        dirty=subprocess.check_output(['git','status','--porcelain'], text=True).splitlines(),
        platform=platform.platform(), python=platform.python_version(), libsndfile=soundfile.__libsndfile_version__,
        cpu=next((line.split(':', 1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
                  if line.startswith('model name')), None),
        packages={p.metadata['Name']: p.version for p in metadata.distributions()},
        sources={'controls': 'project-authored procedural PCM; no external render assets',
                 'release': 'local RM-003 package; license/access in its README and source evidence'},
        seeds=dict(noise_A=4101, noise_B=4102, bootstrap=4110, clap=42),
        resources=dict(control_audio_bytes=sum((args.controls/r['path']).stat().st_size for r in controls),
                       evidence_bytes=sum(p.stat().st_size for p in output.iterdir()),
                       stage_cpu_limits={'timing':500, 'clap':900, 'technical':300, 'report':100},
                       storage_limit_bytes=600_000_000, downloads=0, gpu_seconds=0,
                       cpu_seconds=time.process_time()-start, elapsed_seconds=time.monotonic()-elapsed,
                       stages={p.name: json.loads(p.read_text().splitlines()[-1])
                               for p in sorted(args.stage.glob('*.log')) if p.read_text().strip()},
                       technical=json.loads((args.technical/'stage.json').read_text())),
        inputs={path.name: digest(path.read_bytes()) for path in stage_paths},
    )
    (output/'run.json').write_text(json_text(manifest), encoding='utf-8')
    checksums = ''.join(f'{digest(path.read_bytes())}  {path.name}\n' for path in sorted(output.iterdir()))
    (output/'checksums.sha256').write_text(checksums, encoding='utf-8')


def replay(path):
    subprocess.run(['sha256sum', '-c', 'checksums.sha256'], cwd=path, check=True)
    rows = read_rows(path / 'observations.jsonl')
    validate(read_rows(path / 'controls.jsonl'), rows)
    pairs = paired(rows)
    if pairs != read_rows(path / 'pairs.jsonl'):
        raise ValueError('paired comparison replay mismatch')
    if json_text(summarize(rows, pairs)) != (path / 'summary.json').read_text():
        raise ValueError('summary replay mismatch')
    print(f'Verified {len(rows)} observations and {len(pairs)} paired comparisons.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    build_parser = sub.add_parser('build')
    for name in ('release','controls','stage','technical','commands','output'):
        build_parser.add_argument(name, type=Path)
    sub.add_parser('replay').add_argument('output', type=Path)
    args = parser.parse_args()
    if args.operation == 'build':
        build(args)
    else:
        replay(args.output)


if __name__ == '__main__':
    main()
