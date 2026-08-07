# M4.4-B2.2 Evaluation API Integrity Fix

## Result

B2.2 separates score-based selection from evaluation of a selected candidate. `select_candidate_from_scores` accepts only a finite one-dimensional floating score vector of the fixed candidate count and minimizes it with smallest-ID tie break. `evaluate_selected_candidate` accepts only a non-boolean integer candidate ID and never calls `argmin`. Literal binary one-hot vectors are rejected by the scores API as ambiguous, and are rejected by the selected-ID API by type/shape checks.

## Old Failure and Migration

The old `group_stats(rows, pred, ...)` mixed selection and evaluation. Passing `one_hot(hard_choice)` made it select the zero element instead of evaluating `hard_choice`. The B2 gradient path now encodes the two hard selector choices to an integer and directly evaluates that integer. Proxy and Ridge paths select from scores first, then pass the selected integer to the same evaluator. Recovery is computed separately against named references.

## Corrected Evidence Boundary

The B2 original CSVs remain unchanged. The new corrected files use only frozen scores and the existing mapped ABC rows; ABC was not rerun, and no model, feature, target, alpha, scaler, temperature, step, initialization, seed, logits, or hard choice changed. Final output is explicitly `post_final_implementation_correction`, not an independent final confirmation. The B2.1 difference table contains {'development': 100, 'locked_validation': 50, 'final_test': 100} changed reported gradient rows; corrected gradient equals Ridge and proxy in every group, so this fixes reporting semantics but creates no predictor or gradient selector advantage.

## Residual Risk

The audited B2 chain no longer permits the known score/one-hot/ID confusion. Historical M4 through B1 scripts were searched and reviewed; their direct local-index calculations do not call this mixed API. They remain historical, isolated evaluators rather than retroactively rewritten result generators.
