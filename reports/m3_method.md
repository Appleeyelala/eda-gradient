# M3 Method

M3 assigns logits to complete strict-CEC-validated M2 topologies. Softmax probabilities weight precomputed M1 soft mapped areas. All 300 candidates receive one fixed-seed M1 cost; five selector seeds train all 50 groups. Argmax hardening reuses the selected candidate's M1 hardened netlist, then runs ABC fixed mapping and strict CEC. The M3 branch was evaluated with Slurm jobs 31358 (M1 cost/selector attempt) and 31360 (successful 250-run hardening and analysis).
