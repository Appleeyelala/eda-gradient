# v4 identity analysis

The v4 emitter has a single SOP source module and four wrapper alternatives: `q`,
`q | a`, `q | b`, and `q | (a | b)`. Since `a` and `b` are source implicants,
the construction family only creates three parser/candidate topology hashes over
100 distinct function probes. Function and minterm changes remain inside an
extractor-normalized source assignment and do not create new wrapper topology
identities. The canonical hash correctly ignores module names and serialization;
no hash defect was found.

V5 uses distinct reachable multi-level OR, balanced, Shannon, and partitioned
factor trees. Its Phase A result establishes that real graph variation propagates
to the existing parser identity and the ABC S2/S3 mechanism telemetry.
