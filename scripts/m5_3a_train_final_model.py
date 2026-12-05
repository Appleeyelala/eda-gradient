#!/usr/bin/env python3
"""Freeze the pre-registered final Ridge using only historical M5.2 data."""
import argparse, csv, hashlib, json, platform, sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

def read_csv(path):
    with Path(path).open() as handle: return list(csv.DictReader(handle))
def write_csv(path, rows, fields=None):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=fields or list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)
def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def digest(value): return hashlib.sha256(canonical(value).encode()).hexdigest()
def array_hash(value): return hashlib.sha256(np.asarray(value,dtype='<f8').tobytes()).hexdigest()

def group_regret(rows, scores):
    by={}
    for row,score in zip(rows,scores): by.setdefault(row['group_id'],[]).append((row,float(score)))
    out=[]
    for gid, items in by.items():
        chosen=min(items,key=lambda x:(x[1],int(x[0]['assignment_id'])))[0]
        out.append(float(chosen['area'])-min(float(x[0]['area']) for x in items))
    return float(np.mean(out))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); args=ap.parse_args(); root=args.root.resolve(); rep=root/'reports'
    cfg=json.loads((root/'configs/m5_3a_final_protocol.json').read_text())
    hard=read_csv(rep/'m5_2b_hard_topology_features.csv'); join={(x['group_id'],x['assignment_id']):x for x in read_csv(rep/'m5_2a_candidate_join.csv')}
    split={x['group_id']:int(x['fold']) for x in read_csv(rep/'m5_2a_split_audit.csv')}
    all_names=[x for x in hard[0] if x.startswith('wl_radius_')]; features=['proxy']+all_names
    rows=[]
    for x in hard:
        y=join[(x['group_id'],x['assignment_id'])]
        rows.append({**x,'proxy':float(y['unique_dag_node_count']),'area':float(y['abc_mapped_area']),'fold':split[x['group_id']]})
    if len(rows)!=160 or len({x['group_id'] for x in rows})!=40: raise SystemExit('historical training rows/groups mismatch')
    # Group-aware CV is entirely historical. Filtering is recomputed within each CV fit.
    cv=[]; alpha_results=[]
    for alpha in cfg['alpha_grid']:
        regrets=[]
        for fold in range(5):
            train=[r for r in rows if r['fold']!=fold]; test=[r for r in rows if r['fold']==fold]
            keep=[n for n in features if np.var([float(r[n]) for r in train])>cfg['near_constant_variance']]
            retained=[]
            for n in sorted(keep):
                if not any(np.array_equal([float(r[n]) for r in train],[float(r[m]) for r in train]) for m in retained): retained.append(n)
            sc=StandardScaler().fit(np.array([[float(r[n]) for n in retained] for r in train]))
            model=Ridge(alpha=alpha).fit(sc.transform(np.array([[float(r[n]) for n in retained] for r in train])),np.array([r['area'] for r in train]))
            regret=group_regret(test,model.predict(sc.transform(np.array([[float(r[n]) for n in retained] for r in test])))); regrets.append(regret)
            cv.append({'alpha':alpha,'fold':fold,'mean_group_regret':regret,'retained_features':len(retained),'selected':False})
        alpha_results.append((float(np.mean(regrets)),float(alpha)))
    best=min(x[0] for x in alpha_results); alpha=max(x[1] for x in alpha_results if x[0] <= best+1e-12)
    for row in cv:
        row['selected']=str(row['alpha']==alpha)
    retained=[]; reasons={}
    for n in sorted(features):
        values=np.array([float(r[n]) for r in rows])
        if np.var(values)<=cfg['near_constant_variance']: reasons[n]='zero_or_near_constant'; continue
        duplicate=next((m for m in retained if np.array_equal(values,np.array([float(r[m]) for r in rows]))),None)
        if duplicate is not None: reasons[n]='duplicate_of:'+duplicate; continue
        retained.append(n); reasons[n]='retained'
    X=np.array([[float(r[n]) for n in retained] for r in rows],dtype='<f8'); y=np.array([r['area'] for r in rows],dtype='<f8')
    scaler=StandardScaler().fit(X); model=Ridge(alpha=alpha).fit(scaler.transform(X),y)
    parameters={'feature_names':retained,'scaler_mean':scaler.mean_.astype('<f8').tolist(),'scaler_scale':scaler.scale_.astype('<f8').tolist(),'coefficients':model.coef_.astype('<f8').tolist(),'intercept':float(model.intercept_),'alpha':alpha,'target':'abc_mapped_area'}
    preprocessing={'retained_feature_names':retained,'dropped_features':reasons,'feature_schema_hash':hashlib.sha256(','.join(features).encode()).hexdigest()}
    lineage={'training_group_ids':sorted({r['group_id'] for r in rows}),'training_candidate_keys':[f"{r['group_id']}:{r['assignment_id']}" for r in rows],'training_feature_matrix_hash':array_hash(X),'training_target_hash':array_hash(y),'python':sys.version.split()[0],'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,'platform':platform.platform(),'config_hash':digest(cfg),'code_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()}
    freeze={'schema_version':1,'parameter_hash':digest(parameters),'preprocessing_hash':digest(preprocessing),'training_lineage_hash':digest(lineage)}
    freeze['freeze_bundle_hash']=digest({**freeze,'parameters':parameters,'preprocessing':preprocessing,'lineage':lineage})
    artifact={**parameters,'preprocessing':preprocessing,'lineage':lineage,'hashes':freeze}
    out=root/'artifacts/m5_3a';out.mkdir(parents=True,exist_ok=True); (out/'final_model.json').write_text(json.dumps(artifact,sort_keys=True,indent=2)+'\n'); (out/'final_model_freeze.json').write_text(json.dumps(freeze,sort_keys=True,indent=2)+'\n')
    pred=model.predict(scaler.transform(X)); diagnostics=group_regret(rows,pred)
    write_csv(rep/'m5_3a_final_training_cv.csv',cv)
    write_csv(rep/'m5_3a_final_model_summary.csv',[{'training_groups':40,'training_candidates':160,'selected_alpha':alpha,'retained_features':len(retained),'dropped_features':len(features)-len(retained),'training_mean_group_regret':diagnostics,'scope':'training_set_diagnostic_not_oof_not_confirmation',**freeze}])
    print(json.dumps({'alpha':alpha,'retained':len(retained),'bundle':freeze['freeze_bundle_hash']}))
if __name__=='__main__': main()
