from __future__ import annotations
import hashlib,re
from pathlib import Path
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def norm_blif_hash(path):
 """Name-insensitive reachable BLIF DAG encoding; raw SHA remains separately recorded."""
 text=Path(path).read_text(); blocks=[]; lines=[x.strip() for x in text.splitlines() if x.strip() and not x.lstrip().startswith('#')]; i=0
 while i<len(lines):
  if lines[i].startswith('.names '):
   h=lines[i].split()[1:]; body=[];i+=1
   while i<len(lines) and not lines[i].startswith('.'):
    body.append(lines[i]);i+=1
   blocks.append((h[:-1],h[-1],tuple(body)));continue
  i+=1
 outputs=[]
 for line in lines:
  if line.startswith('.outputs '):outputs.extend(line.split()[1:])
 byout={out:(ins,table) for ins,out,table in blocks}; memo={}
 def node(name, stack=()):
  if name in memo:return memo[name]
  if name in stack:return ('cycle',name)
  if name not in byout:return ('pi',name)
  ins,table=byout[name]; value=('names',tuple(node(x,stack+(name,)) for x in ins),table);memo[name]=value;return value
 payload=repr(tuple(node(x) for x in outputs)).encode();return hashlib.sha256(payload).hexdigest()
def verilog_stats(path):
 t=Path(path).read_text();return {'s1_verilog_sha256':sha(path),'s1_module_count':len(re.findall(r'\bmodule\b',t)),'s1_wire_count':len(re.findall(r'\bwire\b',t)),'s1_assign_count':len(re.findall(r'\bassign\b',t)),'s1_structure_hash':hashlib.sha256(re.sub(r'\s+',' ',t).encode()).hexdigest()}
