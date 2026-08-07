# M4.3-A Ridge Predictor Numerical Stability Audit

## 1. Executive conclusion

1. `1e12` 级预测可稳定复现，且只出现在读取 legacy `cut_count` 的原始输入中。
2. 根因是 M2 旧 cut counter 的无符号下溢，典型值接近 `2^64`，而不是 StandardScaler 泄漏。
3. 这属于 feature-data lineage / preprocessing bug；M3.2 已有正确的 cut-record 重计数，但 M4 又读取了旧 CSV 字段。
4. `cut_count` 的测试标准化值和其 Ridge contribution 主导异常，full/no-proxy/structure-only 受影响；proxy-only 不受影响。
5. proxy 与 hardened_proxy 在数值上完全重复，构成完全共线特征；Ridge 可解但不增加信息。
6. group-held-out 也存在范围外样本，但不是 `1e12` 的充分原因。
7. 最小修复是在新 M4.3-A 输入适配器中从固定 cut records 重计 count；未改 M4.2 原始文件、ABC target、selector 或 CEC。
8. 修复后无 NaN/Inf 且无 `abs(prediction)>1e6` 的外推异常。
9. 修复不使 predictor 超过 proxy，本阶段不主张 selector advantage。
10. 结论为 **F. 多个因素共同导致**，其中 legacy counter 下溢是异常数值的直接根因。

## 2. Reproduction

原始 M4.2 同命令在独立 staging root 复现，具体异常行和贡献在 `m4_3a_outlier_contributions.csv`。本审计的 original/full/alpha=1 统计：`{"CEC_pass_rate": 1.0, "Spearman": 0.8114792368232968, "legal_extraction_rate": 1.0, "maximum_absolute_prediction": 24643272482485.953, "num_abs_predictions_above_1e6": 16, "num_nonfinite_predictions": 0, "pairwise_accuracy": 0.8913333333333333, "predictor_greedy_mean_ABC_regret": 0.0058, "proxy_error_correction_rate": 0.0, "test_MAE": 1971461798598.9182, "test_RMSE": 6970170033197.5205, "tie_aware_recovery": 0.84}`。

异常均在 fold 4；每个 seed 的同一 16 candidate 集合稳定复现。seed 0 的具体 `(group, candidate, target, prediction)` 为：

```text
g000 g000_c00 target=0.23 prediction=-2.46433e+13
g000 g000_c01 target=0.23 prediction=-2.46433e+13
g005 g005_c00 target=0.31 prediction=-2.46433e+13
g005 g005_c01 target=0.23 prediction=-2.46433e+13
g010 g010_c00 target=0.19 prediction=-2.46433e+13
g010 g010_c01 target=0.27 prediction=-2.46433e+13
g015 g015_c00 target=0.27 prediction=-2.46433e+13
g015 g015_c01 target=0.27 prediction=-2.46433e+13
g020 g020_c00 target=0.26 prediction=-2.46433e+13
g020 g020_c01 target=0.26 prediction=-2.46433e+13
g025 g025_c00 target=0.26 prediction=-2.46433e+13
g025 g025_c01 target=0.26 prediction=-2.46433e+13
g030 g030_c00 target=0.26 prediction=-2.46433e+13
g030 g030_c01 target=0.18 prediction=-2.46433e+13
g035 g035_c00 target=0.26 prediction=-2.46433e+13
g035 g035_c01 target=0.26 prediction=-2.46433e+13
```

## 3. Preprocessing audit

实现位于 `scripts/m4_3a_stability_audit.py:fit_fold`：`StandardScaler.fit` 仅对 train rows 执行，test 只调用 transform；同一 names 顺序同时建立 train/test matrix；Ridge intercept 保持 sklearn 默认行为；ABC target 未标准化，没有 inverse transform；每 fold 独立 scaler/model。未发现 scaler leakage、列错位或 intercept/target transform bug。

## 4. Feature range and contribution audit

legacy `cut_count` 有无符号下溢。新输入适配器使用 `artifacts/m2/mapping/<candidate>/cuts/<candidate>.json` 的 cut records 重计；规则与 M3.2 一致。贡献 CSV 展开 `intercept + sum(coef * standardized_feature)`，可直接核验每条异常。

## 5. Collinearity, condition, and shift

`proxy_action_area` 与 `hardened_proxy_area` 完全重复，详见 collinearity CSV。每 fold 的 singular values、effective rank、condition number 与范围外 group 均按 feature set 写入 CSV。存在 group-held-out range shift，但异常预测集中在 legacy count 出现在 test/train split 不一致的 folds。

## 6. Controlled stability experiments and minimal fix

完整受控矩阵在 `m4_3a_stability_experiments.csv`。所有配置的 alpha 在实验前固定，不按 test fold 选择。默认修复是 B：仅替换错误 legacy count 为由固定原始 cut records 计算的 count；zero/near-constant policy 在各训练 fold 内应用，未用 test 信息过滤。

原始 full 最大绝对预测 `2.46433e+13`，修复 B/full 为 `0.842854`；原始 outliers `16`，修复后 `0`。legal extraction 和 CEC 均沿用已有真实 candidate，保持 100%。

## 7. Honest conclusion

本阶段只定位并隔离数值 bug。未改变 target，也未证明 predictor/gradient 优于 proxy；下一步可以在此稳定输入审计完成后，再单独决定是否开展 target audit。
