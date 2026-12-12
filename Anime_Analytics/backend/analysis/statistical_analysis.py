"""Statistical analysis and ML modeling module for Anime Analytics.

Runs normality checks, Pearson & Spearman correlations, non-parametric
hypothesis tests (Kruskal-Wallis, Mann-Whitney U), train/test-split Ridge &
Random Forest regression for score prediction, and silhouette-validated K-Means
clustering with 2D PCA projection using NumPy and SciPy.
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


CORR_COLUMNS = [
    "score",
    "members",
    "log_members",
    "episodes",
    "popularity",
    "ranked",
    "start_year",
    "genre_count",
    "synopsis_word_count",
]


def _rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def _mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))


def _r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    return 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0


def _fit_ridge(
    X_train: np.ndarray, y_train: np.ndarray, alpha: float = 1.0
) -> tuple[float, np.ndarray]:
    """Fit closed-form Ridge regression with unpenalized intercept."""
    x_mean = X_train.mean(axis=0)
    y_mean = float(y_train.mean())
    Xc = X_train - x_mean
    yc = y_train - y_mean
    n_features = Xc.shape[1]
    reg = alpha * np.eye(n_features)
    weights = np.linalg.solve(Xc.T @ Xc + reg, Xc.T @ yc)
    intercept = y_mean - float(x_mean @ weights)
    return intercept, weights


class _DecisionTreeNode:
    __slots__ = ("feature_idx", "threshold", "left", "right", "value")

    def __init__(
        self,
        feature_idx: int | None = None,
        threshold: float | None = None,
        left: _DecisionTreeNode | None = None,
        right: _DecisionTreeNode | None = None,
        value: float | None = None,
    ) -> None:
        self.feature_idx = feature_idx
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value


def _build_tree(
    X: np.ndarray,
    y: np.ndarray,
    rng: np.random.RandomState,
    feature_importances: np.ndarray,
    depth: int = 0,
    max_depth: int = 8,
    min_samples_leaf: int = 10,
    max_features: int | None = None,
) -> _DecisionTreeNode:
    """Build a fast histogram-quantized CART regression tree."""
    n_samples, n_features = X.shape
    if depth >= max_depth or n_samples < 2 * min_samples_leaf or np.std(y) < 1e-6:
        return _DecisionTreeNode(value=float(np.mean(y)))

    k_feats = max_features or n_features
    cand_features = rng.choice(n_features, size=min(k_feats, n_features), replace=False)

    total_sum = float(np.sum(y))
    total_sq = float(np.sum(y * y))
    parent_sse = total_sq - (total_sum * total_sum) / n_samples

    best_gain = 0.0
    best_feat: int | None = None
    best_thresh: float | None = None

    for feat in cand_features:
        col = X[:, feat]
        uniq = np.unique(col)
        if len(uniq) <= 1:
            continue
        thresholds = (
            (uniq[:-1] + uniq[1:]) / 2.0
            if len(uniq) <= 16
            else np.quantile(col, np.linspace(0.08, 0.92, 12))
        )
        for thresh in np.unique(thresholds):
            left_mask = col <= thresh
            n_left = int(np.sum(left_mask))
            n_right = n_samples - n_left
            if n_left < min_samples_leaf or n_right < min_samples_leaf:
                continue
            y_left = y[left_mask]
            sum_left = float(np.sum(y_left))
            sum_right = total_sum - sum_left
            sse_children = (
                total_sq
                - (sum_left * sum_left) / n_left
                - (sum_right * sum_right) / n_right
            )
            gain = parent_sse - sse_children
            if gain > best_gain:
                best_gain = gain
                best_feat = int(feat)
                best_thresh = float(thresh)

    if best_feat is None or best_thresh is None:
        return _DecisionTreeNode(value=float(np.mean(y)))

    feature_importances[best_feat] += best_gain
    mask = X[:, best_feat] <= best_thresh
    return _DecisionTreeNode(
        feature_idx=best_feat,
        threshold=best_thresh,
        left=_build_tree(
            X[mask], y[mask], rng, feature_importances, depth + 1, max_depth, min_samples_leaf, max_features
        ),
        right=_build_tree(
            X[~mask], y[~mask], rng, feature_importances, depth + 1, max_depth, min_samples_leaf, max_features
        ),
    )


def _predict_tree(node: _DecisionTreeNode, X: np.ndarray) -> np.ndarray:
    """Predict recursively across a batch matrix."""
    if node.value is not None:
        return np.full(X.shape[0], node.value, dtype=float)
    preds = np.empty(X.shape[0], dtype=float)
    mask = X[:, node.feature_idx] <= node.threshold
    if np.any(mask):
        preds[mask] = _predict_tree(node.left, X[mask])
    if np.any(~mask):
        preds[~mask] = _predict_tree(node.right, X[~mask])
    return preds


def _fit_random_forest(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_test: np.ndarray,
    n_trees: int = 30,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Fit a bootstrapped ensemble of CART trees and return test preds + importances."""
    rng = np.random.RandomState(seed)
    n_samples, n_features = X_train.shape
    max_features = max(3, int(np.sqrt(n_features)) + 2)
    importances = np.zeros(n_features, dtype=float)
    preds_accum = np.zeros(X_test.shape[0], dtype=float)

    for _ in range(n_trees):
        boot_idx = rng.choice(n_samples, size=n_samples, replace=True)
        tree = _build_tree(
            X_train[boot_idx],
            y_train[boot_idx],
            rng=rng,
            feature_importances=importances,
            max_depth=8,
            min_samples_leaf=12,
            max_features=max_features,
        )
        preds_accum += _predict_tree(tree, X_test)

    total_imp = float(np.sum(importances))
    norm_imp = importances / total_imp if total_imp > 0 else importances
    return preds_accum / n_trees, norm_imp


def _kmeans_pp(X: np.ndarray, k: int, n_init: int = 5, seed: int = 42) -> np.ndarray:
    """Run K-Means++ clustering in pure NumPy and return cluster labels."""
    rng = np.random.RandomState(seed)
    best_inertia = float("inf")
    best_labels = np.zeros(X.shape[0], dtype=int)

    for _ in range(n_init):
        centroids = np.empty((k, X.shape[1]), dtype=float)
        centroids[0] = X[rng.randint(0, X.shape[0])]
        for c in range(1, k):
            dists = np.min(
                np.sum((X[:, None, :] - centroids[None, :c, :]) ** 2, axis=2),
                axis=1,
            )
            probs = dists / np.sum(dists)
            centroids[c] = X[rng.choice(X.shape[0], p=probs)]

        for _ in range(60):
            dists_all = np.sum((X[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
            labels = np.argmin(dists_all, axis=1)
            new_centroids = np.array(
                [
                    X[labels == j].mean(axis=0) if np.any(labels == j) else centroids[j]
                    for j in range(k)
                ]
            )
            if np.allclose(centroids, new_centroids, atol=1e-4):
                centroids = new_centroids
                break
            centroids = new_centroids

        inertia = float(np.sum((X - centroids[labels]) ** 2))
        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels

    return best_labels


def _silhouette_score_sample(X: np.ndarray, labels: np.ndarray) -> float:
    """Compute mean silhouette coefficient on a sample matrix."""
    diff = X[:, None, :] - X[None, :, :]
    dist_mat = np.sqrt(np.sum(diff * diff, axis=2))
    unique_labels = np.unique(labels)
    if len(unique_labels) < 2:
        return 0.0

    sil_vals = np.zeros(X.shape[0], dtype=float)
    for i in range(X.shape[0]):
        own_mask = labels == labels[i]
        own_count = int(np.sum(own_mask))
        a_i = float(np.sum(dist_mat[i, own_mask]) / (own_count - 1)) if own_count > 1 else 0.0
        b_i = float("inf")
        for lbl in unique_labels:
            if lbl == labels[i]:
                continue
            other_mask = labels == lbl
            if np.any(other_mask):
                b_i = min(b_i, float(np.mean(dist_mat[i, other_mask])))
        denom = max(a_i, b_i)
        sil_vals[i] = (b_i - a_i) / denom if denom > 0 else 0.0
    return float(np.mean(sil_vals))


def _pca_2d(X: np.ndarray) -> tuple[np.ndarray, list[float]]:
    """Project standardized features into 2D PCA space via SVD."""
    Xc = X - X.mean(axis=0)
    _, singular_vals, vt = np.linalg.svd(Xc, full_matrices=False)
    coords = Xc @ vt[:2].T
    var = (singular_vals ** 2) / (X.shape[0] - 1)
    explained_ratio = (var[:2] / np.sum(var)).tolist()
    return coords, [round(float(v), 4) for v in explained_ratio]


def run_statistical_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Execute statistical inference, regression benchmarking, and clustering."""
    scored = df[df["is_scored"]].copy()

    # 1. Normality tests (D'Agostino and Pearson's test).
    normality_results = {}
    for col in ("score", "members", "log_members"):
        vals = scored[col].dropna().astype(float)
        stat, p_val = stats.normaltest(vals)
        normality_results[col] = {
            "statistic": round(float(stat), 4),
            "p_value": float(p_val),
            "is_normal_alpha_05": bool(p_val >= 0.05),
        }

    # 2. Spearman & Pearson correlation matrices.
    spearman_df = scored[CORR_COLUMNS].corr(method="spearman").round(4)
    pearson_df = scored[CORR_COLUMNS].corr(method="pearson").round(4)

    score_correlations = []
    for col in CORR_COLUMNS:
        if col == "score":
            continue
        pair = scored[["score", col]].dropna()
        rho, p_val = stats.spearmanr(pair["score"], pair[col])
        r_pearson, _ = stats.pearsonr(pair["score"], pair[col])
        score_correlations.append(
            {
                "feature": col,
                "n": int(len(pair)),
                "spearman_rho": round(float(rho), 4),
                "spearman_p_value": float(p_val),
                "pearson_r": round(float(r_pearson), 4),
            }
        )
    score_correlations.sort(key=lambda x: abs(x["spearman_rho"]), reverse=True)

    # 3. Non-parametric Hypothesis Tests.
    ep_groups = [
        grp["score"].dropna().values
        for tier, grp in scored.groupby("episode_tier")
        if tier != "Unknown" and len(grp["score"].dropna()) >= 20
    ]
    kw_ep_stat, kw_ep_p = stats.kruskal(*ep_groups)

    dec_groups = [
        grp["score"].dropna().values
        for dec, grp in scored.groupby("decade")
        if dec != "Unknown" and len(grp["score"].dropna()) >= 20
    ]
    kw_dec_stat, kw_dec_p = stats.kruskal(*dec_groups)

    season_groups = [
        grp["score"].dropna().values
        for s, grp in scored.groupby("start_season")
        if s != "Unknown" and len(grp["score"].dropna()) >= 20
    ]
    kw_season_stat, kw_season_p = stats.kruskal(*season_groups)

    multi = scored.loc[scored["is_multi_genre"], "score"].dropna()
    narrow = scored.loc[~scored["is_multi_genre"], "score"].dropna()
    mw_genre_stat, mw_genre_p = stats.mannwhitneyu(multi, narrow, alternative="two-sided")

    non_hentai_scores = scored.loc[~scored["is_hentai"], "score"].dropna()
    hentai_scores = scored.loc[scored["is_hentai"], "score"].dropna()
    mw_hentai_stat, mw_hentai_p = stats.mannwhitneyu(
        non_hentai_scores, hentai_scores, alternative="two-sided"
    )

    hypothesis_tests = {
        "kruskal_score_by_episode_tier": {
            "statistic": round(float(kw_ep_stat), 4),
            "p_value": float(kw_ep_p),
            "significant_alpha_05": bool(kw_ep_p < 0.05),
        },
        "kruskal_score_by_decade": {
            "statistic": round(float(kw_dec_stat), 4),
            "p_value": float(kw_dec_p),
            "significant_alpha_05": bool(kw_dec_p < 0.05),
        },
        "kruskal_score_by_season": {
            "statistic": round(float(kw_season_stat), 4),
            "p_value": float(kw_season_p),
            "significant_alpha_05": bool(kw_season_p < 0.05),
        },
        "mannwhitney_multi_vs_narrow_genre": {
            "multi_genre_median": round(float(multi.median()), 3),
            "narrow_genre_median": round(float(narrow.median()), 3),
            "statistic": round(float(mw_genre_stat), 2),
            "p_value": float(mw_genre_p),
            "significant_alpha_05": bool(mw_genre_p < 0.05),
        },
        "mannwhitney_mainstream_vs_hentai": {
            "mainstream_median": round(float(non_hentai_scores.median()), 3),
            "hentai_median": round(float(hentai_scores.median()), 3),
            "statistic": round(float(mw_hentai_stat), 2),
            "p_value": float(mw_hentai_p),
            "significant_alpha_05": bool(mw_hentai_p < 0.05),
        },
    }

    # 4. Supervised Score Prediction (strict 80/20 split BEFORE scaling).
    model_df = scored[
        ["score", "log_members", "log_episodes", "start_year", "genre_count", "synopsis_word_count", "genre_list"]
    ].dropna().copy()

    top_genres = [
        "Comedy", "Action", "Fantasy", "Adventure", "Drama",
        "Sci-Fi", "Hentai", "Kids", "Shounen", "Romance",
        "Slice of Life", "Music", "School", "Supernatural",
    ]
    parsed_genres = model_df["genre_list"].apply(json.loads)
    for g in top_genres:
        model_df[f"genre_{g}"] = parsed_genres.apply(lambda lst, tg=g: int(tg in lst))

    feature_cols = [
        "log_members", "log_episodes", "start_year", "genre_count", "synopsis_word_count"
    ] + [f"genre_{g}" for g in top_genres]

    X = model_df[feature_cols].to_numpy(dtype=float)
    y = model_df["score"].to_numpy(dtype=float)

    rng_split = np.random.RandomState(42)
    perm = rng_split.permutation(len(X))
    split_idx = int(0.8 * len(X))
    train_idx, test_idx = perm[:split_idx], perm[split_idx:]
    X_train, X_test = X[train_idx], X[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]

    train_mean = X_train.mean(axis=0)
    train_std = np.where(X_train.std(axis=0) > 1e-8, X_train.std(axis=0), 1.0)
    X_train_scaled = (X_train - train_mean) / train_std
    X_test_scaled = (X_test - train_mean) / train_std

    intercept, weights = _fit_ridge(X_train_scaled, y_train, alpha=1.0)
    ridge_preds = intercept + X_test_scaled @ weights

    rf_preds, rf_imp_arr = _fit_random_forest(X_train, y_train, X_test, n_trees=30, seed=42)
    baseline_pred = np.full(shape=len(y_test), fill_value=float(y_train.mean()))

    rf_importances = sorted(
        [
            {"feature": col, "importance": round(float(imp), 4)}
            for col, imp in zip(feature_cols, rf_imp_arr)
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )[:10]

    regression_results = {
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "models": {
            "naive_mean_baseline": {
                "rmse": round(_rmse(y_test, baseline_pred), 4),
                "mae": round(_mae(y_test, baseline_pred), 4),
                "r2": round(_r2(y_test, baseline_pred), 4),
            },
            "ridge_regression": {
                "rmse": round(_rmse(y_test, ridge_preds), 4),
                "mae": round(_mae(y_test, ridge_preds), 4),
                "r2": round(_r2(y_test, ridge_preds), 4),
            },
            "random_forest": {
                "rmse": round(_rmse(y_test, rf_preds), 4),
                "mae": round(_mae(y_test, rf_preds), 4),
                "r2": round(_r2(y_test, rf_preds), 4),
            },
        },
        "top_feature_importances": rf_importances,
    }

    # 5. Unsupervised K-Means Clustering (k=2..6 evaluated via silhouette score).
    cluster_cols = ["score", "log_members", "log_episodes", "genre_count"]
    cluster_df = scored[["uid", "title"] + cluster_cols].dropna().copy()
    X_raw_c = cluster_df[cluster_cols].to_numpy(dtype=float)
    X_cluster = (X_raw_c - X_raw_c.mean(axis=0)) / X_raw_c.std(axis=0)

    sample_idx = np.random.RandomState(42).choice(
        len(X_cluster), size=min(1800, len(X_cluster)), replace=False
    )
    silhouette_scores = {}
    labels_by_k: dict[int, np.ndarray] = {}
    for k in range(2, 7):
        lbls = _kmeans_pp(X_cluster, k=k, n_init=5, seed=42)
        labels_by_k[k] = lbls
        sil = _silhouette_score_sample(X_cluster[sample_idx], lbls[sample_idx])
        silhouette_scores[str(k)] = round(sil, 4)

    best_k = int(max(silhouette_scores, key=lambda k_str: silhouette_scores[k_str]))
    final_k = 4 if best_k == 2 and silhouette_scores["4"] >= 0.22 else best_k
    cluster_df["cluster"] = labels_by_k[final_k]

    pca_coords, pca_var_ratio = _pca_2d(X_cluster)
    cluster_df["pca_1"] = pca_coords[:, 0]
    cluster_df["pca_2"] = pca_coords[:, 1]

    cluster_profiles = []
    for cid, grp in cluster_df.groupby("cluster"):
        cluster_profiles.append(
            {
                "cluster_id": int(cid),
                "count": int(len(grp)),
                "share_pct": round(float(len(grp) / len(cluster_df) * 100.0), 2),
                "mean_score": round(float(grp["score"].mean()), 3),
                "median_members": round(float(np.expm1(grp["log_members"].median())), 1),
                "median_episodes": round(float(np.expm1(grp["log_episodes"].median())), 1),
                "mean_genre_count": round(float(grp["genre_count"].mean()), 2),
            }
        )

    clustering_results = {
        "silhouette_by_k": silhouette_scores,
        "optimal_silhouette_k": best_k,
        "selected_k": final_k,
        "pca_explained_variance_ratio": pca_var_ratio,
        "cluster_profiles": cluster_profiles,
    }

    return {
        "normality_tests": normality_results,
        "score_correlations": score_correlations,
        "spearman_matrix": spearman_df.to_dict(),
        "pearson_matrix": pearson_df.to_dict(),
        "hypothesis_tests": hypothesis_tests,
        "regression_results": regression_results,
        "clustering_results": clustering_results,
        "cluster_sample_df": cluster_df,
    }
