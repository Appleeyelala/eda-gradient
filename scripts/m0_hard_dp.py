#!/usr/bin/env python3
import argparse, json
from pathlib import Path

INV_NAME, INV_AREA = "INVx1_ASAP7_75t_R", 0.04
def ident(s):
 s=''.join(c if c.isalnum() or c in '_$' else '_' for c in s)
 return s if s and (s[0].isalpha() or s[0]=='_') else '_'+s

def key(c):
    return (round(c["cost"], 12), c["cell_count"], -len(c.get("covered_internal_nodes", [])),
            c.get("cell_name", ""), c.get("cut_id", ""), c.get("match_id", ""))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("case"); ap.add_argument("topology"); ap.add_argument("matches"); ap.add_argument("output"); ap.add_argument("netlist")
    ap.add_argument("--exclude-cell-substring", action="append", default=[])
    ap.add_argument("--sharing-policy",choices=('report','reject'),default='reject')
    a=ap.parse_args()
    with open(a.topology) as f: topo=json.load(f)
    with open(a.matches) as f: matches=json.load(f)["matches"]
    matches=[m for m in matches if not any(x in m["cell_name"] for x in a.exclude_cell_substring)]
    by_root={}
    for m in matches: by_root.setdefault(m["root"],[]).append(m)
    nodes={n["id"]:n for n in topo["nodes"]}; dp={}; candidates={}
    for n in topo["nodes"]:
        v=n["id"]
        if n["is_constant"]:
            for p in (0,1): dp[(v,p)]={"kind":"constant","cost":0.0,"cell_count":0,"phase":p}
            continue
        if n["is_pi"]:
            dp[(v,0)]={"kind":"pi","cost":0.0,"cell_count":0,"phase":0}
            dp[(v,1)]={"kind":"inv","cost":INV_AREA,"cell_count":1,"cell_name":INV_NAME,"source_phase":0,"phase":1}
            continue
        direct={0:[],1:[]}
        for m in by_root.get(v,[]):
            child=[]; ok=True
            for pin, leaf_pos in enumerate(m["input_permutation"]):
                state=(m["cut_leaves"][leaf_pos], m["input_phases"][pin])
                if state not in dp: ok=False; break
                child.append(state)
            if not ok: continue
            c=dict(m); c.update(kind="match", child_states=[list(x) for x in child],
                                cost=m["cell_area"]+sum(dp[x]["cost"] for x in child),
                                cell_count=1+sum(dp[x]["cell_count"] for x in child))
            direct[m["output_phase"]].append(c)
        # Both phase lists must be sorted before either phase uses the
        # opposite list to construct an explicit output-inverter action.
        for phase_matches in direct.values():
            phase_matches.sort(key=key)
        for p in (0,1):
            allc=list(direct[p])
            if direct[1-p]:
                base=direct[1-p][0]
                allc.append({"kind":"inv","phase":p,"source_phase":1-p,"cell_name":INV_NAME,
                             "cost":base["cost"]+INV_AREA,"cell_count":base["cell_count"]+1,
                             "base":base,"covered_internal_nodes":base.get("covered_internal_nodes",[])})
            allc.sort(key=key)
            if not allc: raise RuntimeError(f"no match for node {v} phase {p}")
            dp[(v,p)]=allc[0]
            candidates[f"{v}:{p}"]={"best":allc[0],"second_best":allc[1] if len(allc)>1 else None,"all":allc}
    po=topo["outputs"][0]; root_state=(po["node"],1 if po["complemented"] else 0)
    expanded=[]; visits={}; unique={}
    def walk(state):
        visits[state]=visits.get(state,0)+1; c=dp[state]
        if c["kind"] in ("pi","constant"): return
        expanded.append({"state":list(state),"selection":c})
        unique.setdefault(state,c)
        if c["kind"]=="inv":
            if "base" in c:
                b=c["base"]; expanded.append({"state":[state[0],c["source_phase"]],"selection":b}); unique.setdefault((state[0],c["source_phase"]),b)
                for x in b.get("child_states",[]): walk(tuple(x))
            else: walk((state[0],c["source_phase"]))
        else:
            for x in c["child_states"]: walk(tuple(x))
    walk(root_state)
    unique_area=sum((c.get("cell_area",INV_AREA) if c["kind"] in ("match","inv") else 0) for c in unique.values())
    # Reusing a primary input (including its complemented phase) does not make
    # the logic DAG shared.  The M0.5 tree-only contract rejects repeated
    # internal/nonconstant mapping states only.
    repeated=any(n>1 and not nodes[s[0]]["is_pi"] and not nodes[s[0]]["is_constant"]
                 for s,n in visits.items())
    result={"circuit":a.case,"root_state":list(root_state),"tree_expanded_area":dp[root_state]["cost"] if not(repeated and a.sharing_policy=='reject') else None,
            "unique_selected_cell_area":unique_area,"expanded_selections":expanded,
            "unique_selections":[{"state":list(s),"selection":c} for s,c in sorted(unique.items())],
            "repeated_states":[{"state":list(s),"visits":n,
                                "is_internal":not nodes[s[0]]["is_pi"] and not nodes[s[0]]["is_constant"]}
                               for s,n in visits.items() if n>1],
            "has_repeated_counting":repeated,"sharing_policy":a.sharing_policy,"tree_like":not repeated,"m1_eligible":not repeated,"dp_states":candidates,
            "tie_break":"cost,cell_count,-covered_nodes,cell_name,cut_id,match_id"}
    result["excluded_cell_substrings"]=a.exclude_cell_substring
    Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    with open(a.output,"w") as f: json.dump(result,f,indent=2,sort_keys=True)
    if repeated and a.sharing_policy=='reject': raise RuntimeError('tree-like covering only: repeated nonterminal DP state')

    pis=topo.get('ordered_pis') or [{"node":n["id"],"name":f"pi{i}"} for i,n in enumerate(x for x in topo["nodes"] if x["is_pi"])]
    names=[ident(x.get('name') or f'pi{i}') for i,x in enumerate(pis)];pi_name={x['node']:names[i] for i,x in enumerate(pis)};wires={}
    ports=", ".join(names+["y"])
    lines=[f"module {ident(a.case)}_m0 ( {ports} );",f"  input {', '.join(names)};","  output y;"]
    def emit(state):
        if state in wires: return wires[state]
        v,p=state; c=dp[state]
        if c["kind"]=="pi": wires[state]=pi_name[v]; return wires[state]
        if c["kind"]=="constant": wires[state]="1'b1" if p else "1'b0"; return wires[state]
        out=f"w_{v}_{p}"; wires[state]=out; lines.append(f"  wire {out};")
        if c["kind"]=="inv":
            src=emit((v,c["source_phase"])); lines.append(f"  assign {out} = ~({src});"); return out
        ins=[emit(tuple(x)) for x in c["child_states"]]
        name=c["cell_name"]
        if "NAND2" in name: expr=f"~({ins[0]}&{ins[1]})"
        elif "NOR2" in name: expr=f"~({ins[0]}|{ins[1]})"
        elif "AND2" in name: expr=f"({ins[0]}&{ins[1]})"
        elif "OR2" in name: expr=f"({ins[0]}|{ins[1]})"
        elif "AO21" in name: expr=f"(({ins[0]}&{ins[1]})|{ins[2]})"
        elif "OA21" in name: expr=f"(({ins[0]}|{ins[1]})&{ins[2]})"
        else: raise RuntimeError(name)
        lines.append(f"  assign {out} = {expr};"); return out
    y=emit(root_state); lines.append(f"  assign y = {y};"); lines.append("endmodule")
    Path(a.netlist).parent.mkdir(parents=True,exist_ok=True); Path(a.netlist).write_text("\n".join(lines)+"\n")
    print(json.dumps({"circuit":a.case,"area":result["tree_expanded_area"],"unique_area":unique_area}))
if __name__=="__main__": main()
