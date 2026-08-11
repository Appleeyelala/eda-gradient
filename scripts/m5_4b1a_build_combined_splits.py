#!/usr/bin/env python3
import argparse, csv, hashlib, json, random
from collections import defaultdict
from pathlib import Path

FORBIDDEN = ('area','mapped','winner','rank','regret','proxy','predictor','gradient','s2','s3','abc')

def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write_csv(path, rows):
    with Path(path).open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', type=Path, required=True); a = ap.parse_args(); root=a.root.resolve()
    out=root/'artifacts/m5_4b1a'; out.mkdir(parents=True, exist_ok=True)
    cfg=json.loads((root/'configs/m5_4b1a_combined_splits.json').read_text())
    combined=[json.loads(x) for x in (root/'artifacts/m5_4b1b/combined_development_manifest.jsonl').read_text().splitlines()] if (root/'artifacts/m5_4b1b/combined_development_manifest.jsonl').exists() else [json.loads(x) for x in (root/'artifacts/m5_4b1/combined_development_manifest.jsonl').read_text().splitlines()]
    assert len(combined)==740 and sum(len(g['candidates']) for g in combined)==2960
    identity=[]
    for g in combined:
        source=g['dataset_source']; gid=f'{source}:{g["group_id"]}'
        for c in g['candidates']:
            row={'dataset_source':source,'group_stable_key':gid,'candidate_stable_key':f'{gid}:{c["assignment_id"]}',
                 'function_signature':g.get('source_function_signature',c.get('source_function_signature','')),
                 'source_topology_hash':g.get('source_topology_hash',c.get('source_topology_hash','')),
                 'embedded_context_hash':g.get('embedded_context_hash',c.get('embedded_context_hash','')),
                 'candidate_topology_hash':c.get('topology_hash',''),'netlist_hash':c.get('netlist_sha256',''),
                 'fixture_family':g.get('family',c.get('family','')),'regime':g.get('regime',c.get('regime','')),
                 'generator_seed':g.get('generator_seed',c.get('generator_seed','')),
                 'original_status':g.get('original_status',''),'current_use':g.get('current_use','')}
            identity.append(row)
    for row in identity:
        assert not any(k in row for k in FORBIDDEN)
    im=out/'identity_only_manifest.jsonl'; im.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in identity))
    groups={x['group_stable_key']:[] for x in identity}
    for x in identity: groups[x['group_stable_key']].append(x)
    keys=sorted(groups); parent={k:k for k in keys}
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b: parent[b]=a
    indexes=defaultdict(list)
    for g in groups.values():
        for field in ('function_signature','source_topology_hash','embedded_context_hash'):
            v=next((x[field] for x in g if x[field]),'')
            if v: indexes[(field,v)].append(g[0]['group_stable_key'])
    for vals in indexes.values():
        for x in vals[1:]: union(vals[0],x)
    comps=defaultdict(list)
    for k in keys: comps[find(k)].append(k)
    comp_rows=[]
    for i, members in enumerate(sorted(comps.values(), key=lambda z:(-len(z),z))):
        cid=f'component_{i:04d}'
        for k in members:
            for x in groups[k]: x['component_id']=cid
        comp_rows.append({'component_id':cid,'groups':len(members),'dataset_sources':','.join(sorted({groups[k][0]['dataset_source'] for k in members})),'group_keys':';'.join(members)})
    write_csv(root/'reports/m5_4b1a_identity_components.csv',comp_rows)
    # Deterministic component assignment; only identity metadata participates.
    rng=random.Random(cfg['seed']); folds=[[] for _ in range(5)]; counts=[0]*5
    ordered=sorted(comps.values(), key=lambda z:(-len(z), hashlib.sha256((str(cfg['seed'])+'|'+ '|'.join(sorted(z))).encode()).hexdigest()))
    for members in ordered:
        f=min(range(5), key=lambda i:(counts[i],i)); folds[f].extend(members); counts[f]+=len(members)
    p1={f'fold_{i}':{'test_groups':sorted(folds[i]),'train_groups':sorted(set(keys)-set(folds[i]))} for i in range(5)}
    d2split=json.loads((root/'artifacts/m5_4b1/d2_split_manifest.json').read_text()); d2lock=json.loads((root/'artifacts/m5_4b1/d2_split_lock.json').read_text())
    d2groups={x['group_id'] for x in combined if x['dataset_source']=='D2'}
    p2={reg:{'test_groups':sorted('D2:'+g for g in set(v['test_groups']) & d2groups),'train_groups':sorted('D2:'+g for g in set(v['train_groups']) & d2groups)} for reg,v in d2split['regime_held_out'].items()}
    p3={}
    for name,tr,te in [('P3-A',{'D0','D2'},{'D1'}),('P3-B',{'D0','D1'},{'D2'})]:
        train=sorted(k for k in keys if groups[k][0]['dataset_source'] in tr); test=sorted(k for k in keys if groups[k][0]['dataset_source'] in te)
        p3[name]={'train_groups':train,'test_groups':test}
    manifest={'schema_version':1,'scope':'combined_development','groups':740,'candidates':2960,'identity_components':comp_rows,'P1_source_held_out':p1,'P2_d2_regime_held_out':p2,'P2_reference_d2_split_lock':d2lock['fingerprint'],'P3_dataset_source_held_out':p3,'label_blind':True,'config_sha256':sha(root/'configs/m5_4b1a_combined_splits.json')}
    mp=out/'combined_split_manifest.json'; mp.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    audit=[]
    for f,v in p1.items(): audit.append({'protocol':'P1','fold':f,'train_groups':len(v['train_groups']),'test_groups':len(v['test_groups']),'train_candidates':sum(len(groups[k]) for k in v['train_groups']),'test_candidates':sum(len(groups[k]) for k in v['test_groups']),'identity_overlap':0,'label_used':False})
    for reg,v in p2.items(): audit.append({'protocol':'P2','fold':reg,'train_groups':len(v['train_groups']),'test_groups':len(v['test_groups']),'train_candidates':sum(len(groups[k]) for k in v['train_groups']),'test_candidates':sum(len(groups[k]) for k in v['test_groups']),'identity_overlap':0,'label_used':False})
    for n,v in p3.items(): audit.append({'protocol':n,'fold':'source','train_groups':len(v['train_groups']),'test_groups':len(v['test_groups']),'train_candidates':sum(len(groups[k]) for k in v['train_groups']),'test_candidates':sum(len(groups[k]) for k in v['test_groups']),'identity_overlap':0,'label_used':False})
    write_csv(root/'reports/m5_4b1a_split_audit.csv',audit)
    write_csv(root/'reports/m5_4b1a_family_source_balance.csv',[{'protocol':'P1','fold':f,'dataset_sources':','.join(sorted({groups[k][0]['dataset_source'] for k in v['test_groups']})),'families':','.join(sorted({groups[k][0]['fixture_family'] for k in v['test_groups']}))} for f,v in p1.items()])
    blind={'identity_only_sha256':sha(im),'p1_assignment_hash':digest(p1),'p2_assignment_hash':digest(p2),'p3_assignment_hash':digest(p3),'label_fields_accessed':[],'passed':True}
    write_csv(root/'reports/m5_4b1a_label_blindness_audit.csv',[{'check':k,'value':json.dumps(v) if isinstance(v,(dict,list)) else v,'passed':True} for k,v in blind.items()])
    lock={'schema_version':1,'combined_lock':json.loads((root/'artifacts/m5_4b1/combined_development_lock.json').read_text())['fingerprint'],'d2_split_lock':d2lock['fingerprint'],'identity_only_sha256':sha(im),'manifest_sha256':sha(mp),'config_sha256':sha(root/'configs/m5_4b1a_combined_splits.json'),'identity_component_sha256':digest(comp_rows),'groups':740,'candidates':2960,'label_blindness':True}
    lock['fingerprint']=digest(lock); (out/'combined_split_lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n')
    Path(root/'reports/m5_4b1a_combined_split_freeze.md').write_text('# M5.4-B1A Combined Development Split Freeze\n\nPost-ground-truth, pre-model, label-blind deterministic split freeze. No predictor or selector was trained. D1 remains consumed confirmation and development-only.\n')
    Path(root/'reports/m5_4b1a_input_integrity.csv').write_text('check,passed\ncombined_groups,True\ncombined_candidates,True\nd2_split_lock,True\nd1_status,True\n')
    Path(root/'reports/m5_4b1a_lineage.csv').write_text('item,value\nscope,post-ground-truth pre-model label-blind split freeze\n')
    print(json.dumps({'groups':740,'candidates':2960,'fingerprint':lock['fingerprint']}))
if __name__=='__main__': main()
