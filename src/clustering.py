"""Fit customer segmentation pipelines and compare them on historical snapshots."""

from itertools import product

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClusterMixin
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    adjusted_rand_score,
    davies_bouldin_score,
    pairwise_distances_argmin,
    silhouette_samples,
    silhouette_score,
)
from sklearn.mixture import GaussianMixture
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, RobustScaler, StandardScaler
from threadpoolctl import threadpool_limits


class WardCentroids(ClusterMixin, BaseEstimator):
    """Fit Ward, then assign unseen customers to the closest fitted centroid."""

    def __init__(self, n_clusters=2):
        self.n_clusters = n_clusters

    def fit(self, x, y=None):
        labels = AgglomerativeClustering(n_clusters=self.n_clusters, linkage="ward").fit_predict(x)
        self.centroids_ = np.vstack([x[labels == label].mean(axis=0) for label in range(self.n_clusters)])
        return self

    def predict(self, x):
        return pairwise_distances_argmin(x, self.centroids_)


def transform_values(frame, log_columns):
    result = frame.copy()
    result[log_columns] = np.log1p(result[log_columns])
    return result


def make_pipeline(config, log_columns):
    k = config["k"]
    algorithm = config["algorithm"]
    models = {
        "kmeans": KMeans(n_clusters=k, n_init=10, random_state=42),
        "ward": WardCentroids(n_clusters=k),
        "gmm": GaussianMixture(n_components=k, n_init=3, random_state=42),
    }
    scaler = StandardScaler() if config["scaler"] == "standard" else RobustScaler()
    return Pipeline([
        ("log", FunctionTransformer(transform_values, kw_args={"log_columns": log_columns})),
        ("scale", scaler),
        ("pca", PCA(n_components=0.90, svd_solver="full") if config["pca"] else "passthrough"),
        ("cluster", models[algorithm]),
    ])


def select_columns(train, columns, threshold=0.95):
    """Retain earlier columns when absolute train correlations exceed threshold."""
    correlations = train[columns].corr().abs()
    retained = []
    for name in columns:
        if train[name].nunique() > 1 and not correlations.loc[name, retained].gt(threshold).any():
            retained.append(name)
    if len(retained) < 2:
        raise ValueError("Cần ít nhất hai đặc trưng có biến thiên sau khi lọc tương quan.")
    return retained


def compare(train, validation, feature_sets, log_columns, max_k):
    rows = []
    # Small matrix operations and repeated fits run faster without BLAS oversubscription.
    with threadpool_limits(limits=1):
        for set_name, algorithm, scaler, pca, k in product(
            feature_sets, ("kmeans", "ward", "gmm"), ("standard", "robust"),
            (False, True), range(2, max_k + 1),
        ):
            columns = feature_sets[set_name]
            config = dict(feature_set=set_name, algorithm=algorithm, scaler=scaler, pca=pca, k=k)
            pipeline = make_pipeline(config, [name for name in columns if name in log_columns])
            pipeline.fit(train[columns])
            transformed = pipeline[:-1].transform(validation[columns])
            labels = pipeline.predict(validation[columns])
            counts = pd.Series(labels).value_counts()
            row = dict(config, n_clusters=len(counts), min_share=counts.min() / len(labels))
            row["eligible"] = len(counts) == k and row["min_share"] >= 0.02
            if 2 <= len(counts) < len(labels):
                row["silhouette"] = silhouette_score(
                    transformed, labels, sample_size=min(len(labels), 2000), random_state=42,
                )
                row["davies_bouldin"] = davies_bouldin_score(transformed, labels)
            model = pipeline[-1]
            if algorithm == "kmeans":
                row["inertia"] = model.inertia_
            if algorithm == "gmm":
                row["bic"] = model.bic(transformed)
            baseline = validation.baseline_segment.to_numpy()
            if 2 <= len(set(baseline)) < len(baseline):
                row["rfm_silhouette"] = silhouette_score(
                    transformed, baseline, sample_size=min(len(baseline), 2000), random_state=42,
                )
                row["rfm_davies_bouldin"] = davies_bouldin_score(transformed, baseline)
            rows.append(row)
    return pd.DataFrame(rows)


def bootstrap_ari(pipeline, train, reference, repetitions=20):
    """Compare labels on one fixed historical reference for each refit."""
    from sklearn.base import clone

    rng = np.random.default_rng(42)
    labels = pipeline.predict(reference)
    scores = []
    with threadpool_limits(limits=1):
        for _ in range(repetitions):
            sample = train.iloc[rng.integers(len(train), size=len(train))]
            labels_sample = clone(pipeline).fit(sample).predict(reference)
            scores.append(adjusted_rand_score(labels, labels_sample))
    return pd.DataFrame({"iteration": range(1, repetitions + 1), "ari": scores})


def boundary_cases(pipeline, frame, labels, limit=2000):
    """Report negative Silhouette among up to 2,000 sampled customers."""
    positions = np.random.default_rng(42).choice(len(frame), min(len(frame), limit), replace=False)
    sampled_labels = np.asarray(labels)[positions]
    if not 2 <= len(np.unique(sampled_labels)) < len(positions):
        return pd.DataFrame(columns=["customer_id", "segment", "silhouette"])
    sample = frame.iloc[positions]
    values = silhouette_samples(pipeline[:-1].transform(sample), sampled_labels)
    result = pd.DataFrame({"customer_id": sample.index, "segment": sampled_labels, "silhouette": values})
    return result.loc[result.silhouette < 0].sort_values("silhouette")
