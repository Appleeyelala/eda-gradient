#!/usr/bin/env python3
"""Build fixed-bin topology-aware descriptors from a frozen shared DAG."""
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import math
from m5_1_soft_shared_dag import candidate_frontend_features, verilog_shared_dag

LEVEL_MAX=12; DELTA_BINS=tuple(range(-12,13)); PATH_MAX=12

def _levels(dag):
    memo={}
    def level(node):
        if node in memo:return memo[node]
        n=dag.nodes[node];memo[node]=0 if n.op=='PI' else 1+max((level(c) for c,_ in n.children),default=0);return memo[node]
    return {node:level(node) for node in dag.nodes}

def topology_descriptors(path):
    dag=verilog_shared_dag(path); levels=_levels(dag); fan=Counter()
    for n in dag.nodes.values():
        for c,_ in n.children:fan[c]+=1
    features={}
    def put(name,value):features[name]=float(value)
    for l in range(LEVEL_MAX+1):
        put(f'level_operator_count_{l}',sum(n.op!='PI' and levels[k]==l for k,n in dag.nodes.items()))
        put(f'level_and_count_{l}',sum(n.op=='AND' and levels[k]==l for k,n in dag.nodes.items()))
        put(f'level_or_count_{l}',sum(n.op=='OR' and levels[k]==l for k,n in dag.nodes.items()))
        put(f'level_inversion_edge_count_{l}',sum(inv and levels[k]==l for n in dag.nodes.values() for c,inv in n.children for k in [c]))
    put('max_level_width',max(Counter(levels.values()).values(),default=0))
    put('depth_weighted_operator_count',sum(levels[k]*1 for k,n in dag.nodes.items() if n.op!='PI'))
    for delta in DELTA_BINS:
        put(f'edge_level_delta_{delta:+d}',sum(levels[k]-levels[c]==delta for k,n in dag.nodes.items() for c,_ in n.children))
    paths=Counter(); polarity_paths=Counter(); support={}; leaves={}
    def path_info(node):
        if node in paths:return paths[node],polarity_paths[node],support[node],leaves[node]
        n=dag.nodes[node]
        if n.op=='PI':result=(1,1,1,{node})
        else:
            child=[path_info(c) for c,_ in n.children]
            result=(sum(x[0] for x in child),sum(x[1] for x in child),sum(x[2] for x in child),set().union(*(x[3] for x in child)))
            # Each complemented edge flips polarity for paths through that child.
            result=(result[0],sum(((-1 if inv else 1)*x[1]) for (_,inv),x in zip(n.children,child)),result[2],result[3])
        paths[node],polarity_paths[node],support[node],leaves[node]=result;return result
    path_info(dag.root)
    for l in range(PATH_MAX+1):put(f'path_length_hist_{l}',sum(paths[k]==l for k in dag.nodes if levels[k]==levels[dag.root]))
    put('root_path_multiplicity',paths[dag.root]);put('root_polarity_path_balance',polarity_paths[dag.root])
    # PI port profiles capture how topology connects the fixed interface to
    # the context. They are structural path descriptors, not function IDs.
    for pi in range(4):
        node='pi_pi%d' % pi
        put(f'pi{pi}_fanout',fan[node])
        put(f'pi{pi}_level',levels.get(node,-1))
        parents=[n for n in dag.nodes.values() if any(c==node for c,_ in n.children)]
        put(f'pi{pi}_parent_and_count',sum(n.op=='AND' for n in parents))
        put(f'pi{pi}_parent_or_count',sum(n.op=='OR' for n in parents))
        put(f'pi{pi}_parent_inversion_count',sum(inv for n in dag.nodes.values() for c,inv in n.children if c==node))
    motifs=Counter()
    for parent in dag.nodes.values():
        for child,_ in parent.children:
            for grand,_ in dag.nodes[child].children:motifs[(dag.nodes[child].op,dag.nodes[grand].op)]+=1
    for left in ('AND','OR'):
        for right in ('AND','OR'):put(f'two_hop_motif_{left}_{right}',motifs[(left,right)])
    # Fixed-bucket Weisfeiler-Lehman local motifs retain bounded association
    # structure without exposing a raw whole-graph topology hash or IDs.
    colors={k:('PI' if n.op=='PI' else n.op) for k,n in dag.nodes.items()}
    for radius in range(1,4):
        next_colors={}
        buckets=Counter()
        for k,n in dag.nodes.items():
            token=n.op+'('+','.join(sorted(('!' if inv else '')+colors[c] for c,inv in n.children))+')'
            next_colors[k]=token
            bucket=int(hashlib.sha256(token.encode()).hexdigest()[:8],16)%32
            buckets[bucket]+=1
        for bucket in range(32):put(f'wl_radius_{radius}_bucket_{bucket}',buckets[bucket])
        colors=next_colors
    for fo in range(5):put(f'fanin2_fanout_{fo}',sum(n.op!='PI' and len(n.children)==2 and fan[k]==fo for k,n in dag.nodes.items()))
    put('reconvergent_diamond_count',sum(max(0,fan[k]-1) for k,n in dag.nodes.items() if n.op!='PI'))
    shared=[(k,n) for k,n in dag.nodes.items() if n.op!='PI' and fan[k]>1]
    put('shared_parent_multiplicity_sum',sum(fan[k] for k,_ in shared));put('shared_node_count_descriptor',len(shared));put('shared_depth_sum',sum(levels[k] for k,_ in shared))
    for size in range(1,9):put(f'cut_support_size_{size}',sum(len(leaves[k])==size for k in dag.nodes))
    put('distinct_leaf_set_count',len({tuple(sorted(x)) for x in leaves.values()}));put('max_cut_support_size',max((len(x) for x in leaves.values()),default=0))
    return dag.topology_hash(),features

def feature_names():
    names=[]
    for prefix in ('level_operator_count','level_and_count','level_or_count','level_inversion_edge_count'):
        names += [f'{prefix}_{l}' for l in range(LEVEL_MAX+1)]
    names += ['max_level_width','depth_weighted_operator_count']+[f'edge_level_delta_{d:+d}' for d in DELTA_BINS]
    names += [f'path_length_hist_{l}' for l in range(PATH_MAX+1)]+['root_path_multiplicity','root_polarity_path_balance']
    for pi in range(4): names += [f'pi{pi}_fanout',f'pi{pi}_level',f'pi{pi}_parent_and_count',f'pi{pi}_parent_or_count',f'pi{pi}_parent_inversion_count']
    names += [f'two_hop_motif_{a}_{b}' for a in ('AND','OR') for b in ('AND','OR')]
    names += [f'wl_radius_{radius}_bucket_{bucket}' for radius in range(1,4) for bucket in range(32)]
    names += [f'fanin2_fanout_{x}' for x in range(5)]+['reconvergent_diamond_count','shared_parent_multiplicity_sum','shared_node_count_descriptor','shared_depth_sum']
    names += [f'cut_support_size_{x}' for x in range(1,9)]+['distinct_leaf_set_count','max_cut_support_size']
    return names
