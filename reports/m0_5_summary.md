# M0.5 Summary

M0.5 replaces substring CEC parsing with strict structured results, makes the production mapper read AIGER, removes case-dependent PI naming, and adds explicit tree-only reject/report policies. The intentional AND-vs-OR fixture is rejected. Case 1-5 remain the regression area baseline; case6 is diagnostic only in report mode and is rejected in M1-ready mode.

No M1, Softmax, gradient, e-graph, PyTorch, or SmoothE functionality is implemented.
