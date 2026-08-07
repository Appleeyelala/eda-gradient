#!/usr/bin/env python3
"""Restore the B2 frozen model by hash and freeze C1 label-free decisions."""
import argparse, csv, hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from m4_4b2_evaluation_api import decode_joint_choice, encode_joint_choice, select_candidate_from_scores
from m4_4b2_frozen_evaluation import fit_predict, load, sha


def read_jsonl(path): return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer=csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n"); writer.writeheader(); writer.writerows(rows)


def restore_model(root, config, freeze):
    """Recover missing B2 serialized parameters only if its recorded hash matches."""
    train = load(root, "development")
    _, model = fit_predict(train, train, config["frozen_b2"]["feature_columns"], "absolute", config["frozen_b2"]["ridge_alpha"])
    actual_model_hash=sha(model)
    if actual_model_hash != freeze["model_coefficients_hash"]:
        raise RuntimeError("cannot restore frozen B2 coefficients: expected %s, got %s" % (freeze["model_coefficients_hash"], actual_model_hash))
    if sha({"mean":model["scaler_mean"], "scale":model["scaler_scale"]}) != freeze["scaler_fingerprint"]:
        raise RuntimeError("cannot restore frozen B2 scaler: scaler hash mismatch")
    return model


def score(candidate, model, features):
    values=np.array([float(candidate[f]) for f in features], dtype=float)
    mean=np.array(model["scaler_mean"], dtype=float); scale=np.array(model["scaler_scale"], dtype=float)
    return float(np.dot((values-mean)/scale, np.array(model["coef"], dtype=float)) + float(model["intercept"]))


def frozen_gradient(scores, gradient, seed):
    torch.manual_seed(seed)
    logits_a=torch.nn.Parameter(torch.zeros(2)); logits_b=torch.nn.Parameter(torch.zeros(2))
    optimizer=torch.optim.Adam([logits_a,logits_b],lr=gradient["learning_rate"]); costs=torch.tensor(scores)
    for _ in range(gradient["steps"]):
        pa=torch.softmax(logits_a/gradient["temperature"],0); pb=torch.softmax(logits_b/gradient["temperature"],0)
        loss=(pa[:,None]*pb[None,:]).reshape(-1).dot(costs); optimizer.zero_grad(); loss.backward(); optimizer.step()
    return {"selected_index":encode_joint_choice(int(logits_a.argmax()),int(logits_b.argmax())),"logits_a":logits_a.detach().numpy(),"logits_b":logits_b.detach().numpy()}


def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); args=parser.parse_args(); root=args.root.resolve()
    config=json.loads((root/"configs/m4_4c1_replication.json").read_text()); freeze=json.loads((root/"artifacts/m4_4b2/model_freeze.json").read_text()); out=root/"artifacts/m4_4c1"
    if (out/"prediction_lock.json").exists(): raise RuntimeError("predictions are already frozen; refusing mutation")
    subprocess.run([sys.executable,str(root/"scripts/m4_4c1_verify_locks.py"),"--root",str(root)],check=True)
    if subprocess.run(["git","merge-base","--is-ancestor",config["frozen_b2"]["evaluation_api_commit"],"HEAD"],cwd=root).returncode:
        raise RuntimeError("configured evaluation API commit is not an ancestor of the active code")
    model=restore_model(root, config, freeze); groups=read_jsonl(out/"replication_manifest.jsonl"); rows=[]
    for group in groups:
        candidates=[]
        for candidate in sorted(group["candidates"], key=lambda x:(x["choice_a"],x["choice_b"])):
            candidates.append({"candidate_id":candidate["candidate_id"],"topology_hash":candidate["topology_hash"],"choice_a":candidate["choice_a"],"choice_b":candidate["choice_b"],"proxy_action_area":float(candidate["aig_nodes"])*0.04,"inversion_edges":float(candidate["inversion_edges"]),"depth":float(candidate["depth"])})
        scores=np.array([score(c,model,config["frozen_b2"]["feature_columns"]) for c in candidates],dtype=float)
        proxy=np.array([c["proxy_action_area"] for c in candidates],dtype=float)
        ridge=select_candidate_from_scores(scores); proxy_id=select_candidate_from_scores(proxy)
        corner=np.array([float(np.dot(np.eye(4)[i],scores)) for i in range(4)])
        soft=select_candidate_from_scores(corner)
        hard_by_seed=[]
        for seed in config["frozen_b2"]["seeds"]:
            optimized=frozen_gradient(scores,config["frozen_b2"]["gradient"],seed)
            hard=int(optimized["selected_index"]); a,b=decode_joint_choice(hard)
            if encode_joint_choice(a,b)!=hard: raise RuntimeError(f"{group['group_id']}: encode/decode mismatch")
            hard_by_seed.append((seed,hard,optimized))
        if any(hard != ridge for _,hard,_ in hard_by_seed): raise RuntimeError(f"{group['group_id']}: frozen gradient did not recover Ridge hard optimum")
        for i,candidate in enumerate(candidates):
            row={"group_id":group["group_id"],"candidate_id":candidate["candidate_id"],"topology_hash":candidate["topology_hash"],"joint_candidate_id":i,"choice_a":candidate["choice_a"],"choice_b":candidate["choice_b"],"canonical_proxy_score":proxy[i],"ridge_hard_score":scores[i],"soft_one_hot_corner_score":corner[i],"proxy_selected_candidate":proxy_id,"ridge_selected_candidate":ridge,"soft_corner_selected_candidate":soft}
            for seed,hard,optimized in hard_by_seed:
                row[f"gradient_hardened_candidate_seed_{seed}"]=hard
                row[f"gradient_logits_a_seed_{seed}"]=json.dumps(optimized["logits_a"].tolist())
                row[f"gradient_logits_b_seed_{seed}"]=json.dumps(optimized["logits_b"].tolist())
            rows.append(row)
    write_csv(out/"frozen_predictions.csv",rows)
    prediction_hash=hashlib.sha256((out/"frozen_predictions.csv").read_bytes()).hexdigest()
    lock=json.loads((out/"replication_lock.json").read_text())
    payload={"schema_version":1,"state":"frozen_pre_abc","replication_lock_fingerprint":lock["fingerprint"],"prediction_sha256":prediction_hash,"model":model,"b2_model_coefficients_hash":freeze["model_coefficients_hash"],"b2_scaler_fingerprint":freeze["scaler_fingerprint"],"evaluation_api_commit":config["frozen_b2"]["evaluation_api_commit"],"abc_labels_read":False}
    (out/"frozen_model.json").write_text(json.dumps(model,indent=2,sort_keys=True)+"\n")
    (out/"prediction_lock.json").write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"groups":len(groups),"predictions":len(rows),"prediction_sha256":prediction_hash,"abc_labels_read":False},sort_keys=True))


if __name__=="__main__": main()
