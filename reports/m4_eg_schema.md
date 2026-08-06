# M4 E-Graph Schema

Each group has a root e-class and one e-node alternative per verified M2 candidate. Each e-node stores an operator tag, ordered child PI e-class IDs, candidate provenance, and root-candidate status. The extraction provenance points to the candidate AIG whose strict CEC result and ABC area are already recorded.

This is deliberately a shallow minimal bridge: it proves selector semantics over `e-class -> e-node alternatives`, serialization, acyclic validation, and hard extraction provenance. It does not claim that internal AIG nodes have been merged into a complete congruence-closed e-graph.
