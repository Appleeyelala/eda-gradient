#!/usr/bin/env python3
"""Minimal congruence-aware, acyclic shared-DAG extraction bridge.

This is deliberately not a complete equality-saturation e-graph: it has no
union-find/rebuild or rewrite engine.  It does preserve EClass identity during
reachable hard extraction, and rejects cycles before a netlist is emitted.
"""
from dataclasses import dataclass
import hashlib, json

@dataclass(frozen=True)
class ENode:
    op: str
    children: tuple = ()       # (eclass_id, complemented) pairs
    pi: int | None = None
    def key(self): return (self.op, self.children, self.pi)

@dataclass
class EClass:
    eclass_id: str
    alternatives: list

class ExtractionError(ValueError): pass

class SharedDAG:
    def __init__(self, root, nodes, order): self.root,self.nodes,self.order=root,nodes,order
    def structural(self, node=None, memo=None):
        node=self.root if node is None else node; memo={} if memo is None else memo
        if node in memo:return memo[node]
        n=self.nodes[node]
        if n.op=='PI': value=('PI',n.pi)
        else:value=(n.op,tuple(('!' if inv else '')+self.structural(ch,memo) for ch,inv in n.children))
        memo[node]=json.dumps(value,separators=(',',':'));return memo[node]
    def topology_hash(self):
        # Canonical DFS IDs retain fanout identity while ignoring source EClass names.
        ids={}; rows=[]
        def walk(node):
            if node in ids:return ids[node]
            ident=len(ids);ids[node]=ident;n=self.nodes[node]
            children=[(walk(child),inv) for child,inv in n.children]
            rows.append((ident,n.op,n.pi,children));return ident
        root=walk(self.root)
        return hashlib.sha256(json.dumps({'root':root,'nodes':sorted(rows)},separators=(',',':')).encode()).hexdigest()
    def metrics(self):
        fan={x:0 for x in self.nodes}
        for n in self.nodes.values():
            for child,_ in n.children: fan[child]=fan.get(child,0)+1
        def unfolded(x):
            n=self.nodes[x]
            return 0 if n.op=='PI' else 1+sum(unfolded(c) for c,_ in n.children)
        def depth(x):
            n=self.nodes[x]
            return 0 if n.op=='PI' else 1+max((depth(c) for c,_ in n.children),default=0)
        logic=[n for n in self.nodes.values() if n.op!='PI']
        return {'unique_dag_node_count':len(logic),'tree_unfolded_node_count':unfolded(self.root),
                'reachable_eclass_count':len(self.nodes),'operator_count':len(logic),
                'inversion_edge_count':sum(inv for n in self.nodes.values() for _,inv in n.children),
                'shared_node_count':sum(n.op!='PI' and fan[k]>1 for k,n in self.nodes.items()),
                'max_fanout':max(fan.values(),default=0),'reconvergence_count':sum(max(0,v-1) for v in fan.values()),
                'logic_depth':depth(self.root),'fanout_histogram':json.dumps({str(k):list(fan.values()).count(k) for k in sorted(set(fan.values()))},sort_keys=True)}
    def verilog(self,module='shared_dag'):
        pis=sorted({n.pi for n in self.nodes.values() if n.op=='PI'})
        def ref(i,inv):
            x='pi%d'%self.nodes[i].pi if self.nodes[i].op=='PI' else 'n_'+i
            return '~('+x+')' if inv else x
        lines=['module %s(%s);'%(module,','.join(['pi%d'%i for i in pis]+['y'])),
               'input '+','.join('pi%d'%i for i in pis)+';','output y;']
        logic=[i for i in self.order if self.nodes[i].op!='PI']
        if logic:lines.append('wire '+','.join('n_'+i for i in logic)+';')
        for i in logic:
            n=self.nodes[i]; a=[ref(c,v) for c,v in n.children]
            if n.op=='AND': e=' & '.join('('+x+')' for x in a)
            elif n.op=='OR': e=' | '.join('('+x+')' for x in a)
            else: raise ExtractionError('unknown operator '+n.op)
            lines.append('assign n_%s = %s;'%(i,e))
        lines+=['assign y = '+ref(self.root,False)+';','endmodule','']
        return '\n'.join(lines),len(logic)

class EGraph:
    def __init__(self, root, eclasses):
        self.root=root;self.eclasses={x.eclass_id:x for x in eclasses}
        if root not in self.eclasses:raise ExtractionError('unknown root eclass')
    def extract(self, selection):
        nodes,order,active={},[],[]
        def visit(eid):
            if eid in nodes:return eid
            if eid in active:raise ExtractionError('cycle: '+' -> '.join(active[active.index(eid):]+[eid]))
            ec=self.eclasses.get(eid)
            if ec is None:raise ExtractionError('illegal child eclass: '+eid)
            pick=selection.get(eid,0)
            if isinstance(pick,bool) or not isinstance(pick,int) or not 0<=pick<len(ec.alternatives):raise ExtractionError('missing/invalid reachable choice: '+eid)
            en=ec.alternatives[pick]
            if en.op not in ('PI','AND','OR'):raise ExtractionError('unknown operator: '+en.op)
            if en.op=='PI' and (en.pi is None or en.children):raise ExtractionError('phase/PI error: '+eid)
            if en.op!='PI' and not en.children:raise ExtractionError('operator has no children: '+eid)
            active.append(eid); children=[]
            for child,inv in en.children:
                if not isinstance(inv,bool):raise ExtractionError('phase error: '+eid)
                children.append((visit(child),inv))
            active.pop();nodes[eid]=ENode(en.op,tuple(children),en.pi);order.append(eid);return eid
        root=visit(self.root);return SharedDAG(root,nodes,order)

def encode(choice_a,choice_b):
    if choice_a not in (0,1) or choice_b not in (0,1):raise ValueError('choices must be 0/1')
    return 2*choice_a+choice_b
def decode(candidate):
    if candidate not in range(4):raise ValueError('candidate must be 0..3')
    return candidate//2,candidate%2
