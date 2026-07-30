#!/usr/bin/env python3
"""Differentiable selector over complete topology candidates."""
import argparse,json,math,random,time
from pathlib import Path
import torch,yaml
torch.set_default_dtype(torch.float64)
def soft_cost(logits,costs,T):
 p=torch.softmax(logits/T,dim=0); return (p*costs).sum(),p
def train(group,cfg,seed):
 torch.manual_seed(seed); random.seed(seed); costs=torch.tensor([x['m1_soft_area'] for x in group['candidates']],dtype=torch.float64); logits=torch.nn.Parameter(torch.zeros(len(costs)));opt=torch.optim.Adam([logits],lr=cfg['learning_rate']); logs=[];start=time.monotonic()
 for step in range(cfg['steps']+1):
  T=cfg['initial_temperature']*(cfg['final_temperature']/cfg['initial_temperature'])**(step/max(1,cfg['steps']));loss,p=soft_cost(logits,costs,T)
  if not torch.isfinite(loss):raise ValueError('NaN/Inf topology soft loss')
  if step<cfg['steps']:
   opt.zero_grad();loss.backward();gn=float(logits.grad.norm());
   if not torch.isfinite(logits.grad).all():raise ValueError('NaN/Inf topology gradient')
   opt.step()
  else:gn=0.0
  if step%cfg['log_interval']==0 or step==cfg['steps']:
   ent=float(-(p*torch.log(p.clamp_min(1e-300))).sum());logs.append({'step':step,'temperature':T,'soft_loss':float(loss),'entropy':ent,'max_probability':float(p.max()),'gradient_norm':gn,'argmax_topology':group['candidates'][int(p.argmax())]['topology_id']})
 _,p=soft_cost(logits,costs,cfg['final_temperature']); i=int(p.argmax()); selected=group['candidates'][i]
 return {'group_id':group['group_id'],'seed':seed,'selected_topology':selected['topology_id'],'selected_index':i,'final_probabilities':[float(x) for x in p],'final_soft_cost':float((p*costs).sum()),'final_entropy':float(-(p*torch.log(p.clamp_min(1e-300))).sum()),'final_max_probability':float(p.max()),'training_steps':cfg['steps'],'runtime_seconds':time.monotonic()-start,'logs':logs,'candidates':group['candidates']}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--groups',type=Path,required=True);ap.add_argument('--config',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--logs',type=Path,required=True);a=ap.parse_args();cfg=yaml.safe_load(a.config.open());groups=json.load(a.groups.open());out=[]
 for seed in cfg['selector_seeds']:
  for g in groups:
   r=train(g,cfg,seed); d=a.output/f'seed_{seed}';d.mkdir(parents=True,exist_ok=True);(d/(g['group_id']+'.json')).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n'); out.append(r); a.logs.joinpath(f'seed_{seed}').mkdir(parents=True,exist_ok=True);(a.logs/f'seed_{seed}'/(g['group_id']+'.jsonl')).write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in r['logs']))
 (a.output/'all_results.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'groups':len(groups),'seeds':len(cfg['selector_seeds']),'runs':len(out)},sort_keys=True))
if __name__=='__main__':main()
