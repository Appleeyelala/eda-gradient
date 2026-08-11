#!/usr/bin/env python3
"""Leakage-checked train-only Ridge helpers for M5.4-B2B."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def make_inner_folds(groups, components, count, seed, protocol):
    """Deterministically assign indivisible identity components to inner folds."""
    by_component = defaultdict(list)
    for group in sorted(groups):
        by_component[components[group]].append(group)
    ordered = sorted(
        by_component.items(),
        key=lambda item: (-len(item[1]), hashlib.sha256(f"{seed}:{protocol}:{item[0]}".encode()).hexdigest()),
    )
    folds = [[] for _ in range(min(count, len(ordered)))]
    for _, member in ordered:
        target = min(range(len(folds)), key=lambda i: (len(folds[i]), i))
        folds[target].extend(member)
    return [sorted(fold) for fold in folds if fold]


def preprocess_fit(rows, names, near_constant_variance):
    """Fit every preprocessing operation on this training partition only."""
    matrix = np.asarray([[row["values"][name] for name in names] for row in rows], dtype=float)
    if not np.isfinite(matrix).all():
        raise ValueError("NaN/Inf in training features")
    retained, removed = [], []
    for index, name in enumerate(names):
        variance = float(np.var(matrix[:, index]))
        if variance == 0.0:
            removed.append((name, "zero_variance"))
        elif variance <= near_constant_variance:
            removed.append((name, "near_constant"))
        else:
            retained.append(index)
    deduplicated = []
    for index in retained:
        duplicate = next((prior for prior in deduplicated if np.array_equal(matrix[:, index], matrix[:, prior])), None)
        if duplicate is None:
            deduplicated.append(index)
        else:
            removed.append((names[index], "duplicate_of:" + names[duplicate]))
    if not deduplicated:
        raise ValueError("all features removed by train-only preprocessing")
    kept_names = [names[index] for index in deduplicated]
    scaler = StandardScaler().fit(matrix[:, deduplicated])
    metadata = {
        "retained_features": kept_names,
        "removed_features": removed,
        "feature_order": kept_names,
        "scaler_mean": scaler.mean_.tolist(),
        "scaler_scale": scaler.scale_.tolist(),
        "preprocessing_hash": digest({"retained": kept_names, "removed": removed,
                                      "mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist()}),
    }
    return scaler, metadata


def transform(rows, names, retained, scaler):
    values = np.asarray([[row["values"][name] for name in retained] for row in rows], dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("NaN/Inf in held-out features")
    return scaler.transform(values)


def _pair_rows(rows, x):
    pairs, targets, weights = [], [], []
    grouped = defaultdict(list)
    for index, row in enumerate(rows):
        grouped[row["group"]].append(index)
    for group, indices in grouped.items():
        if len(indices) != 4:
            raise ValueError(f"{group}: expected 4 candidates")
        indices.sort(key=lambda index: rows[index]["assignment_id"])
        for left in range(4):
            for right in range(left + 1, 4):
                i, j = indices[left], indices[right]
                pairs.append(x[i] - x[j])
                targets.append(rows[i]["area"] - rows[j]["area"])
                weights.append(1.0 / 6.0)
    return np.asarray(pairs), np.asarray(targets), np.asarray(weights)


def fit_predict(train, test, names, specification, alpha, near_constant_variance):
    scaler, metadata = preprocess_fit(train, names, near_constant_variance)
    retained = metadata["retained_features"]
    x_train = transform(train, names, retained, scaler)
    x_test = transform(test, names, retained, scaler)
    target = specification["target"]
    if target == "pairwise":
        pair_x, pair_y, weights = _pair_rows(train, x_train)
        # Difference targets eliminate the intercept; candidate ranking uses w dot x.
        model = Ridge(alpha=alpha, fit_intercept=False).fit(pair_x, pair_y, sample_weight=weights)
        scores = (x_test + scaler.mean_ / scaler.scale_) @ model.coef_
        training_weight = "1/6 per unordered pair"
    else:
        y = np.asarray([row["area"] - (row["proxy"] if target == "residual" else 0.0) for row in train])
        model = Ridge(alpha=alpha).fit(x_train, y, sample_weight=np.full(len(train), 0.25))
        scores = model.predict(x_test)
        if target == "residual":
            scores = scores + np.asarray([row["proxy"] for row in test])
        training_weight = "1/4 per candidate"
    if not np.isfinite(scores).all():
        raise ValueError("NaN/Inf predictions")
    raw = model.coef_ / scaler.scale_
    metadata.update({
        "alpha": float(alpha), "parameter_hash": digest({"alpha": float(alpha), "coef": model.coef_.tolist(),
                                                             "intercept": float(model.intercept_)}),
        "training_weight": training_weight, "coefficient_scaled": model.coef_.tolist(),
        "coefficient_raw": raw.tolist(), "intercept": float(model.intercept_),
        "condition_number": float(np.linalg.cond(x_train)),
    })
    return scores, metadata
