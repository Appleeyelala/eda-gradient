#!/usr/bin/env python3
import argparse,json,math,random,re,time
from pathlib import Path
import torch,yaml
torch.set_default_dtype(torch.float64)
def load(p): return json.load(open(p))
def state_key(s): return f'{s[0]}:{s[1]}'
class Model(torch.nn.Module):
 def __init__(self,g):
  super().__init__()
  if not g.get('m1_eligible') or not g.get('tree_like'):raise ValueError('M1 training requires an eligible tree-like action graph')
  self.g=g;self.logits=torch.nn.ParameterDict({k.replace(':','_'):torch.nn.Parameter(torch.zeros(len(s['actions']))) for k,s in g['states'].items() if not s['terminal']})
 def costs(self,T):
  c={};probs={};qs={}
  for k in self.g['topological_states']:
   s=self.g['states'][k]
   if s['terminal']:c[k]=torch.tensor(s['terminal_cost']);continue
   q=torch.stack([torch.tensor(a['local_area'])+sum((c[state_key(x)] for x in a['child_states']),torch.tensor(0.0)) for a in s['actions']])
   l=self.logits[k.replace(':','_')];p=torch.softmax(l/T,0);c[k]=(p*q).sum();probs[k]=p;qs[k]=q
  return c,probs,qs
def harden(g,probs=None,rng=None):
 selected={};area=0.0
 def walk(k):
  nonlocal area
  s=g['states'][k]
  if s['terminal']:return
  if rng is not None:i=rng.randrange(len(s['actions']))
  elif probs is None:i=0
  else:i=int(torch.argmax(probs[k]).item())
  a=s['actions'][i];selected[k]=a;area+=a['local_area']
  for x in a['child_states']:walk(state_key(x))
 walk(state_key(g['root_state']));return area,selected
def oracle(g):
 c={};choice={}
 for k in g['topological_states']:
  s=g['states'][k]
  if s['terminal']:c[k]=s['terminal_cost'];continue
  vals=[a['local_area']+sum(c[state_key(x)] for x in a['child_states']) for a in s['actions']];i=min(range(len(vals)),key=lambda x:(round(vals[x],12),s['actions'][x]['action_id']));c[k]=vals[i];choice[k]=i
 return c[state_key(g['root_state'])],choice
def expr(cell,ins):
 if 'NAND2' in cell:return f'~({ins[0]} & {ins[1]})'
 if 'NOR2' in cell:return f'~({ins[0]} | {ins[1]})'
 if 'AND2' in cell:return f'({ins[0]} & {ins[1]})'
 if 'OR2' in cell:return f'({ins[0]} | {ins[1]})'
 if 'AO21' in cell:return f'(({ins[0]} & {ins[1]}) | {ins[2]})'
 if 'OA21' in cell:return f'(({ins[0]} | {ins[1]}) & {ins[2]})'
 raise ValueError('unsupported cell '+cell)
def emit(g,sel,path):
 names={x['node']:x.get('name',f'pi{i}') for i,x in enumerate(g['ordered_pis'])};w={};lines=[]
 def go(k):
  if k in w:return w[k]
  v,p=map(int,k.split(':'));s=g['states'][k]
  if s['terminal']:
   w[k]=names.get(v,"1'b1" if p else "1'b0");return w[k]
  a=sel[k];ins=[go(state_key(x)) for x in a['child_states']];out=f'w_{v}_{p}';w[k]=out;lines.append(f'  wire {out};')
  e=f'~({ins[0]})' if a['kind']=='pi_inv' else expr(a['cell_name'],ins)
  if a.get('extra_inv') and a['kind']!='pi_inv':e=f'~({e})'
  lines.append(f'  assign {out} = {e};');return out
 pis=[names[x['node']] for x in g['ordered_pis']];y=go(state_key(g['root_state']));head=[f'module {re.sub("[^A-Za-z0-9_$]","_",g["circuit"])}_m1 ( {", ".join(pis+["y"])} );',f'  input {", ".join(pis)};','  output y;'];Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text('\n'.join(head+lines+[f'  assign y = {y};','endmodule'])+'\n')
def train(g,cfg,seed,logpath):
 torch.manual_seed(seed);m=Model(g);opt=torch.optim.Adam(m.parameters(),lr=cfg['learning_rate']);root=state_key(g['root_state']);logs=[];start=time.time()
 for step in range(cfg['steps']+1):
  T=cfg['initial_temperature']*(cfg['final_temperature']/cfg['initial_temperature'])**(step/max(1,cfg['steps']))
  c,p,q=m.costs(T);loss=c[root]
  if not torch.isfinite(loss):raise ValueError('NaN/Inf loss')
  if step<cfg['steps']:
   opt.zero_grad();loss.backward();gn=math.sqrt(sum(float((x.grad*x.grad).sum()) for x in m.parameters() if x.grad is not None));
   if not math.isfinite(gn):raise ValueError('NaN/Inf gradient')
   opt.step()
  else:gn=0.0
  if step%cfg['log_interval']==0 or step==cfg['steps']:
   ha,hs=harden(g,p);ents=[float(-(x*torch.log(x.clamp_min(1e-300))).sum()) for x in p.values()];mx=[float(x.max()) for x in p.values()];logs.append({'step':step,'temperature':T,'soft_loss':float(loss),'argmax_hard_area':ha,'root_entropy':ents[list(p).index(root)],'mean_entropy':sum(ents)/len(ents),'root_max_probability':float(p[root].max()),'mean_max_probability':sum(mx)/len(mx),'gradient_norm':gn,'hard_action_ids':{k:a['action_id'] for k,a in hs.items()},'finite':True})
 Path(logpath).parent.mkdir(parents=True,exist_ok=True);Path(logpath).write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in logs));return m,logs,time.time()-start
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--action-graph',required=True);ap.add_argument('--config',required=True);ap.add_argument('--seed',type=int,required=True);ap.add_argument('--log',required=True);ap.add_argument('--summary',required=True);ap.add_argument('--covering',required=True);ap.add_argument('--netlist',required=True);a=ap.parse_args();g=load(a.action_graph);cfg=yaml.safe_load(open(a.config));m,logs,rt=train(g,cfg,a.seed,a.log);c,p,q=m.costs(cfg['final_temperature']);area,sel=harden(g,p);oa,_=oracle(g);emit(g,sel,a.netlist);res={'case':g['circuit'],'seed':a.seed,'initial_soft_area':logs[0]['soft_loss'],'final_soft_area':logs[-1]['soft_loss'],'hardened_area':area,'oracle_area':oa,'runtime_seconds':rt,'selected_actions':{k:v['action_id'] for k,v in sel.items()},'final_probabilities':{k:[float(x) for x in v] for k,v in p.items()}};Path(a.summary).parent.mkdir(parents=True,exist_ok=True);Path(a.summary).write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');Path(a.covering).parent.mkdir(parents=True,exist_ok=True);Path(a.covering).write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
