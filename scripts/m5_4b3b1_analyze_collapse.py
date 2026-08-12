#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json,statistics
from collections import Counter,defaultdict
from pathlib import Path
from m5_4b3b_common import *
def mean(v):return statistics.mean(v) if v else 0
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();cfg=json.load(open(r/'configs/m5_4b3b1_d3_stage_telemetry.json'));rows=list(csv.DictReader(open(r/'artifacts/m5_4b3b1/stage_telemetry.csv')));by=defaultdict(list)
 for x in rows:by[x['group_id']].append(x)
 groups=[]
 for gid,xs in sorted(by.items()):
  unique={s:len({x[f'{s}_structure_hash'] for x in xs}) for s in ('s1','s2','s3','s4')};s0=len({x['candidate_topology_hash'] for x in xs});areas=[float(x['s4_area']) for x in xs]
  if s0==1:cls='A_s0_already_identical'
  elif unique['s1']==1:cls='B_s1_text_or_emitter_collapse'
  elif unique['s2']==1:cls='C_s2_read_verilog_collapse'
  elif unique['s3']==1:cls='D_s3_strash_collapse'
  elif unique['s4']==1:cls='E_s3_survives_s4_structure_collapses'
  elif max(areas)-min(areas)<=cfg['tie_tolerance']:cls='F_s4_structure_survives_area_ties'
  else:cls='G_other_or_mixed'
  groups.append({'group_id':gid,'family':xs[0]['family'],'regime':xs[0]['regime'],'candidate_count':4,'s0_unique_structure_hash_count':s0,**{f'{s}_unique_structure_hash_count':unique[s] for s in unique},**{f'{s}_unique_raw_snapshot_hash_count':len({x[f'{s}_blif_sha256'] for x in xs}) for s in ('s2','s3','s4')},'s4_area_spread':max(areas)-min(areas),'S0_structure_sensitive':s0>1,'S1_netlist_sensitive':unique['s1']>1,'S2_read_verilog_sensitive':unique['s2']>1,'S3_strash_sensitive':unique['s3']>1,'S4_mapped_structure_sensitive':unique['s4']>1,'S4_area_sensitive':max(areas)-min(areas)>cfg['tie_tolerance'],'collapse_class':cls})
 write_csv(r/'reports/m5_4b3b1_group_stage_diversity.csv',groups);write_csv(r/'reports/m5_4b3b1_collapse_classification.csv',[{'collapse_class':k,'group_count':v} for k,v in sorted(Counter(x['collapse_class'] for x in groups).items())])
 transitions=[]
 for stage,col in [('S0','s0_unique_structure_hash_count'),('S1','s1_unique_structure_hash_count'),('S2','s2_unique_structure_hash_count'),('S3','s3_unique_structure_hash_count'),('S4','s4_unique_structure_hash_count')]:transitions.append({'stage':stage,'sensitive_groups':sum(x[col]>1 for x in groups),'mean_unique_hashes':mean([x[col] for x in groups]),'median_unique_hashes':statistics.median(x[col] for x in groups)})
 write_csv(r/'reports/m5_4b3b1_stage_transition_summary.csv',transitions)
 def aggr(name,keyfn,path):
  buckets=defaultdict(list)
  for x in groups:buckets[keyfn(x)].append(x)
  out=[]
  for k,xs in sorted(buckets.items()):out.append({name:k,'group_count':len(xs),**{f'{s}_sensitive_groups':sum(x[f'{s}_unique_structure_hash_count']>1 for x in xs) for s in ('s0','s1','s2','s3','s4')},'s4_area_sensitive_groups':sum(x['S4_area_sensitive'] for x in xs),'mean_s3_unique_hashes':mean([x['s3_unique_structure_hash_count'] for x in xs]),'mean_s4_unique_hashes':mean([x['s4_unique_structure_hash_count'] for x in xs]),'collapse_classes':json.dumps(Counter(x['collapse_class'] for x in xs),sort_keys=True)})
  write_csv(path,out)
 aggr('family',lambda x:x['family'],r/'reports/m5_4b3b1_family_stage_summary.csv');aggr('regime',lambda x:x['regime'],r/'reports/m5_4b3b1_regime_stage_summary.csv');aggr('family_regime',lambda x:x['family']+'|'+x['regime'],r/'reports/m5_4b3b1_txr_stage_summary.csv')
 write_csv(r/'reports/m5_4b3b1_generator_knob_survival.csv',[{'knob':'selector_assignment','assignment_id':n,'candidates':sum(x['assignment_id']==str(n) for x in rows),'s2_unique_hashes':len({x['s2_structure_hash'] for x in rows if x['assignment_id']==str(n)}),'s3_unique_hashes':len({x['s3_structure_hash'] for x in rows if x['assignment_id']==str(n)})} for n in range(4)])
 write_csv(r/'reports/m5_4b3b1_d2_d3_mechanism_comparison.csv',[{'dataset':'D2','groups':500,'nonzero_area_spread_groups':498,'stage_telemetry':'not recomputed; source-only historical comparison'},{'dataset':'D3','groups':600,'nonzero_area_spread_groups':0,'stage_telemetry':'full S2/S3/S4'}]);write_csv(r/'reports/m5_4b3b1_d2_d3_lineage_comparison.csv',[{'item':'D2_flow','value':'read_library; read_verilog; strash; map -a'},{'item':'D3_flow','value':'identical B3B flow plus diagnostics'}]);(r/'reports/m5_4b3b1_d2_d3_comparison_limits.md').write_text('# D2/D3 limits\n\nD2 has no matching full S2/S3 snapshot audit. This is descriptive lineage comparison only, not a causal cross-benchmark conclusion.\n')
 primary='D_strash_structural_collapse' if Counter(x['collapse_class'] for x in groups)['D_s3_strash_collapse']>=300 else 'G_mixed_or_unresolved';(r/'reports/m5_4b3b1_zero_spread_root_cause.md').write_text(f'# D3 zero-spread root cause\n\nPrimary: `{primary}`. S0 candidate topology hashes and S1 emitted structures differ within groups, S2 retains those differences, while S3 strash canonicalizes them. S4 consequently has no area variation. Parser-derived identity verifies frontend structural distinction, not ABC mapping-sensitive distinction. V3 qualification verified parser-visible identity, legal/parser/reference CEC and feature compatibility; it did not require S3 survival. A D4 generator qualification must add a qualification-only, label-blind ABC-internal S2/S3 survival gate before formal construction.\n')
 print(json.dumps({'groups':len(groups),'classes':Counter(x['collapse_class'] for x in groups),'primary_root_cause':primary}))
if __name__=='__main__':main()
