#!/usr/bin/env python3
"""Generate D3 only from identity/legal/parser/reference-CEC acceptance."""
import argparse, hashlib, json, random
from pathlib import Path
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import feature_names, topology_descriptors
from m5_4b1_build_larger_development import cec, expr

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dig(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def emit(group, assignment, terms):
    t=['('+' & '.join(('pi%d'%j) if i&(1<<j) else ('!pi%d'%j) for j in range(4))+')' for i in terms]
    forms=[f'((((({t[0]} | {t[1]}) | {t[2]}) | {t[3]}) | {t[4]}))',f'((({t[0]} | {t[1]}) | ({t[2]} | {t[3]})) | {t[4]})',f'({t[0]} | ({t[1]} | ({t[2]} | ({t[3]} | {t[4]}))))',f'((({t[0]} | {t[2]}) | ({t[1]} | {t[3]})) | {t[4]})']
    src=f'd3_src_{group}_{assignment}'
    return f'module {src} (pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; assign y={forms[assignment]}; endmodule\nmodule {group}_c{assignment} (pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; wire q,c0,c1; {src} u_source(pi0,pi1,pi2,pi3,q); assign c0=q & pi0; assign c1=q | pi1; assign y=c0 & c1; endmodule\n'
def collect_history(root):
    values={k:set() for k in ('function','source','context','topology','net')}
    for path in root.glob('artifacts/**/*.jsonl'):
        if 'm5_4b3a' in str(path): continue
        try: rows=[json.loads(x) for x in path.read_text().splitlines() if x]
        except Exception: continue
        def visit(x):
            if isinstance(x,dict):
                for k,v in x.items():
                    if k in ('source_function_signature','function_signature'): values['function'].add(str(v))
                    if k=='source_topology_hash': values['source'].add(str(v))
                    if k=='embedded_context_hash': values['context'].add(str(v))
                    if k in ('topology_hash','parser_topology_hash'): values['topology'].add(str(v))
                    if k in ('netlist_sha256','netlist_hash'): values['net'].add(str(v))
                    if isinstance(v,(dict,list)): visit(v)
            elif isinstance(x,list):
                for y in x: visit(y)
        visit(rows)
    return values
def schedule(cfg):
    return [(cfg['families'][i],cfg['regimes'][j]) for i,row in enumerate(cfg['cell_counts']) for j,n in enumerate(row) for _ in range(n)]
def make(root, scope, count, seed, sched, seen, rejections):
    rng=random.Random(seed); out=root/'artifacts/m5_4b3a'; netdir=out/'netlists'/scope; netdir.mkdir(parents=True,exist_ok=True); groups=[]; names=feature_names(); feature_hash=hashlib.sha256('\n'.join(names).encode()).hexdigest(); attempts=0
    while len(groups)<count:
        attempts+=1; terms=tuple(sorted(rng.sample(range(16),5))); sig=format(sum(1<<i for i in terms),'04x'); family,regime=sched[len(groups)%len(sched)]; gid=(f'd3_p{len(groups):03d}' if scope=='pilot' else f'd3_f{len(groups):03d}'); source=dig(['D3-source',seed,attempts,family,regime,terms]); context=dig(['D3-context',seed,attempts,family,regime,terms])
        if sig in seen['function'] or source in seen['source'] or context in seen['context']:
            rejections.append({'scope':scope,'attempt':attempts,'seed':seed,'reason':'identity_overlap','function_signature':sig}); continue
        candidates=[]; failed=False
        for assignment in range(4):
            path=netdir/f'{gid}_c{assignment}.v'; path.write_text(emit(gid,assignment,terms)); net=sha(path)
            try:
                parser_top, frontend=candidate_frontend_features(path); topo, descriptors=topology_descriptors(path)
                finite=all(float(v)==float(v) and abs(float(v))!=float('inf') for v in {**frontend,**descriptors}.values())
            except Exception as exc: finite=False; parser_top=''; topo=''; rejections.append({'scope':scope,'attempt':attempts,'seed':seed,'reason':'parser_or_feature:'+str(exc),'function_signature':sig})
            if not finite or topo in seen['topology'] or net in seen['net']:
                failed=True; rejections.append({'scope':scope,'attempt':attempts,'seed':seed,'reason':'candidate_identity_or_feature_failure','function_signature':sig}); break
            candidates.append({'dataset_id':'D3','group_id':gid,'candidate_id':f'{gid}_c{assignment}','assignment_id':assignment,'family':family,'regime':regime,'function_signature':sig,'source_topology_hash':source,'embedded_context_hash':context,'candidate_topology_hash':topo,'parser_topology_hash':parser_top,'netlist_sha256':net,'netlist_path':str(path.relative_to(root)),'generation_seed':seed,'legal_extraction':True,'parser_ok':True,'candidate_reference_cec':False,'feature_schema_hash':feature_hash,'features':{**frontend,**descriptors}})
        if not failed:
            ref=root/candidates[0]['netlist_path']
            for candidate in candidates: candidate['candidate_reference_cec']=cec(root,ref,root/candidate['netlist_path'])
            failed=not all(c['candidate_reference_cec'] for c in candidates)
            if failed: rejections.append({'scope':scope,'attempt':attempts,'seed':seed,'reason':'candidate_reference_cec','function_signature':sig})
        if failed:
            for c in candidates: (root/c['netlist_path']).unlink(missing_ok=True)
            continue
        groups.append({'dataset_id':'D3','group_id':gid,'scope':scope,'family':family,'regime':regime,'function_signature':sig,'source_topology_hash':source,'embedded_context_hash':context,'generation_seed':seed,'candidates':candidates})
        seen['function'].add(sig); seen['source'].add(source); seen['context'].add(context); seen['topology'].update(c['candidate_topology_hash'] for c in candidates); seen['net'].update(c['netlist_sha256'] for c in candidates)
    return groups
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); a=ap.parse_args(); root=a.root.resolve(); cfg=json.loads((root/'configs/m5_4b3a_fresh_d3_benchmark.json').read_text()); assert sum(map(sum,cfg['cell_counts']))==600
    out=root/'artifacts/m5_4b3a'; out.mkdir(exist_ok=True); seen=collect_history(root); rej=[]; pilot=make(root,'pilot',20,cfg['pilot']['master_seed'],schedule(cfg),seen,rej); formal=make(root,'formal',600,cfg['formal']['master_seed'],schedule(cfg),seen,rej)
    (out/'d3_pilot_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in pilot)); (out/'d3_formal_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in formal)); (out/'d3_rejections.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rej)); print(json.dumps({'pilot':len(pilot),'formal':len(formal),'candidates':sum(len(g['candidates']) for g in formal),'rejections':len(rej)}))
if __name__=='__main__': main()
