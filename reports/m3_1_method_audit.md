# M3.1 Method Audit

The audit reads every M3 group, seed, candidate list, final probability vector, training loss, hardening result, and CEC result. It recomputes the topology objective as `sum(probability * M1 soft cost)` and uses tie-aware epsilon `1e-9`. ABC remains a discrete verifier.
