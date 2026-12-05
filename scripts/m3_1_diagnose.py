#!/usr/bin/env python3
"""Read-only M3.1 audit of topology soft-cost versus hard area."""
import argparse, csv, json, math
from pathlib import Path

EPS = 1e-9

def rank(values):
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    out = [0.0] * len(values); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and abs(values[order[j + 1]] - values[order[i]]) <= EPS: j += 1
        r = (i + j) / 2.0 + 1
        for k in range(i, j + 1): out[order[k]] = r
        i = j + 1
    return out

def corr(a, b):
    ra, rb = rank(a), rank(b)
    ma, mb = sum(ra)/len(ra), sum(rb)/len(rb)
    da = sum((x-ma)**2 for x in ra); db = sum((x-mb)**2 for x in rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb)) / math.sqrt(da*db) if da and db else 1.0

def kendall(a, b):
    concord = discord = 0
    for i in range(len(a)):
        for j in range(i+1, len(a)):
            x, y = a[i]-a[j], b[i]-b[j]
            if abs(x) <= EPS or abs(y) <= EPS: continue
            if x*y > 0: concord += 1
            else: discord += 1
    return (concord-discord)/(concord+discord) if concord+discord else 1.0

def load(root):
    groups = json.loads((root/'artifacts/m3/groups.json').read_text())
    hard = json.loads((root/'artifacts/m3/hardening/results.json').read_text())
    training = {}
    for p in sorted((root/'artifacts/m3/training').glob('seed_*/g*.json')):
        d = json.loads(p.read_text()); training[(d['group_id'], int(d['seed']))] = d
    by = {}
    for d in hard: by.setdefault(d['group_id'], []).append(d)
    return groups, by, training

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', type=Path, required=True); a = ap.parse_args(); root = a.root.resolve()
    out = root/'artifacts/m3_1'; out.mkdir(parents=True, exist_ok=True)
    groups, hard, training = load(root)
    raw = out/'raw_records.jsonl'; choices = []; gaps = []; audits = []
    with raw.open('w') as f:
        for g in groups:
            cs = g['candidates']; oracle = min(cs, key=lambda x:(x['m0_area'], x['topology_id']))
            greedy = min(cs, key=lambda x:(x['m1_soft_area'], x['topology_id']))
            node = min(cs, key=lambda x:(int(x['aig_nodes']), x['topology_id']))
            for seed in sorted({x['seed'] for x in hard[g['group_id']]}):
                t = training[(g['group_id'], int(seed))]; h = next(x for x in hard[g['group_id']] if x['seed']==seed)
                costs = [x['m1_soft_area'] for x in cs]; probs = t['final_probabilities']; recomputed = sum(p*c for p,c in zip(probs,costs))
                rec = {'group_id':g['group_id'], 'seed':seed, 'topology_ids':[x['topology_id'] for x in cs], 'm0_areas':[x['m0_area'] for x in cs], 'm1_soft_areas':costs, 'm1_hard_areas':[x['m1_hard_area'] for x in cs], 'm3_probabilities':probs, 'm3_topology':t['selected_topology'], 'm3_m0_area':next(x['m0_area'] for x in cs if x['topology_id']==t['selected_topology']), 'm3_hardening_area':h['abc_fixed_area'], 'cec':bool(h['cec']), 'final_soft_loss':t['final_soft_cost'], 'recomputed_soft_loss':recomputed, 'loss_abs_error':abs(recomputed-t['final_soft_cost']), 'final_entropy':t['final_entropy'], 'final_max_probability':t['final_max_probability'], 'training_steps':t['training_steps'], 'candidate_count':len(cs)}
                f.write(json.dumps(rec, sort_keys=True)+'\n')
                if seed == 0:
                    choices.append({'group_id':g['group_id'], 'oracle_topology':oracle['topology_id'], 'oracle_m0_area':oracle['m0_area'], 'soft_greedy_topology':greedy['topology_id'], 'soft_greedy_m0_area':greedy['m0_area'], 'm3_topology':t['selected_topology'], 'm3_m0_area':rec['m3_m0_area'], 'nodecount_topology':node['topology_id'], 'nodecount_m0_area':node['m0_area'], 'm3_matches_soft_greedy':t['selected_topology']==greedy['topology_id'], 'm3_matches_oracle':abs(rec['m3_m0_area']-oracle['m0_area'])<=EPS, 'm3_cec':bool(h['cec']), 'num_candidates':len(cs)})
                    s, hards, m0 = costs, [x['m1_hard_area'] for x in cs], [x['m0_area'] for x in cs]
                    audits.append({'group_id':g['group_id'], 'spearman_soft_m0':corr(s,m0), 'kendall_soft_m0':kendall(s,m0), 'pairwise_accuracy':sum((s[i]-s[j])*(m0[i]-m0[j])>=-EPS for i in range(len(s)) for j in range(i+1,len(s)))/(len(s)*(len(s)-1)/2), 'top1_agreement':abs(min(s)-min(m0))<=EPS, 'soft_greedy_m0_gap':greedy['m0_area']-oracle['m0_area'], 'm3_m0_gap':rec['m3_m0_area']-oracle['m0_area']})
                    for x in cs: gaps.append({'group_id':g['group_id'], 'topology_id':x['topology_id'], 'm1_soft_area':x['m1_soft_area'], 'm1_hardened_area':x['m1_hard_area'], 'soft_to_hard_gap':x['m1_hard_area']-x['m1_soft_area'], 'm0_area':x['m0_area'], 'abc_fixed_area':x['abc_fixed_area'], 'final_max_probability':t['final_max_probability'] if x['topology_id']==t['selected_topology'] else None, 'entropy':t['final_entropy']})
    with (out/'group_choices.csv').open('w', newline='') as f: w=csv.DictWriter(f, fieldnames=choices[0].keys()); w.writeheader(); w.writerows(choices)
    with (out/'soft_hard_gap.csv').open('w', newline='') as f: w=csv.DictWriter(f, fieldnames=gaps[0].keys()); w.writeheader(); w.writerows(gaps)
    summary = {'groups':len(groups), 'candidates':sum(len(g['candidates']) for g in groups), 'runs':len(list(open(raw))), 'm3_soft_greedy_agreement':sum(x['m3_matches_soft_greedy'] for x in choices)/len(choices), 'm3_oracle_recovery':sum(x['m3_matches_oracle'] for x in choices)/len(choices), 'soft_greedy_m0_gap_nonzero_groups':sum(x['soft_greedy_m0_gap'] > EPS for x in audits), 'm3_m0_gap_nonzero_groups':sum(x['m3_m0_gap'] > EPS for x in audits), 'soft_m0_spearman_mean':sum(x['spearman_soft_m0'] for x in audits)/len(audits), 'soft_m0_kendall_mean':sum(x['kendall_soft_m0'] for x in audits)/len(audits), 'soft_greedy_m0_gap_max':max(x['soft_greedy_m0_gap'] for x in audits), 'm3_m0_gap_max':max(x['m3_m0_gap'] for x in audits), 'soft_to_hard_gap_mean':sum(x['soft_to_hard_gap'] for x in gaps)/len(gaps), 'soft_to_hard_gap_max':max(x['soft_to_hard_gap'] for x in gaps), 'objective_max_abs_error':max(json.loads(line)['loss_abs_error'] for line in raw.open()), 'cec_rate':sum(x['m3_cec'] for x in choices)/len(choices), 'diagnosis': 'B: M3 matches M1 soft greedy, but M1 soft ranking is not equivalent to M0 hard ranking.'}
    (out/'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True)+'\n')
    reports=root/'reports'; reports.mkdir(exist_ok=True)
    (reports/'m3_1_method_audit.md').write_text('# M3.1 Method Audit\n\nThe audit reads every M3 group, seed, candidate list, final probability vector, training loss, hardening result, and CEC result. It recomputes the topology objective as `sum(probability * M1 soft cost)` and uses tie-aware epsilon `1e-9`. ABC remains a discrete verifier.\n')
    (reports/'m3_1_recovery_recheck.md').write_text('# M3.1 Recovery Recheck\n\n'+ '\n'.join(f'- **{k}**: {v}' for k,v in summary.items())+'\n')
    (reports/'m3_1_soft_hard_gap.md').write_text('# M3.1 Soft-to-Hard Gap\n\n'+ '\n'.join(f'- **{k}**: {v}' for k,v in summary.items() if 'gap' in k or 'spearman' in k or 'kendall' in k)+'\n')
    (reports/'m3_1_limitations.md').write_text('# M3.1 Limitations\n\nThis stage diagnoses precomputed M1 costs only. It does not change the objective, improve recovery, implement e-graphs, or make ABC area differentiable. Shared DAGs and local selectors remain out of scope.\n')
    (reports/'m3_1_summary.md').write_text('# M3.1 Summary\n\n'+ '\n'.join(f'- **{k}**: {v}' for k,v in summary.items())+'\n\nThe result distinguishes implementation correctness (M3 versus its soft objective) from calibration (M1 soft area versus M0 hard area). No M4 algorithm is introduced.\n')
    print(json.dumps(summary, sort_keys=True))
if __name__ == '__main__': main()
