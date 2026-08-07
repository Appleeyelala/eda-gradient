# M4.3-B Target and Ranking Objective Audit

## Executive result
All inputs use M4.3-A recomputed cut records; legacy counts are rejected. The best observed method is `absolute/proxy-only` with regret `0.0052`. Proxy baseline remains 0.0052. No claim of selector advantage is made unless the CSV shows all required correction and bootstrap criteria.

Absolute, relative mean/min, proxy-residual and within-training-group pairwise Ridge use the same GroupKFold candidate protocol. Test ABC values are not model inputs; target permutation invariance and group isolation are tested. The duplicate proxy control is reported separately.

See objective summary, group decisions, bootstrap intervals and gradient recovery CSVs for all results. Legal extraction and CEC are inherited unchanged from the same 200 verified candidates.
