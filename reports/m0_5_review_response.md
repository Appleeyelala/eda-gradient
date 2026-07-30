# M0.5 Review Response

| Finding | Status | Response |
|---|---|---|
| CEC false positive | fixed | Strict full-line parser, failure precedence, structured JSON |
| Tree-expanded versus DAG area | fixed for tree-only scope | reject mode blocks shared results; report remains diagnostic |
| Hard-coded topology | fixed | production mapper reads AIGER |
| Self-confirming match test | partially fixed | CEC remains final authority; independent negative verifier remains limited |
| Reproducibility | fixed | pinned bootstrap and path overrides |
| Cut count terminology | fixed | explicit record categories |
