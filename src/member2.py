"""Command-line entry points for historical model selection and final evaluation."""

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.metrics import davies_bouldin_score, silhouette_score
from threadpoolctl import threadpool_limits

from .clustering import bootstrap_ari, boundary_cases, compare, make_pipeline, select_columns
from .validation import (
    FINAL_CUTOFF, HORIZON, RFM, fitted_rates, outcomes, read_snapshot,
    read_transactions, score_segments,
)


def write_evaluation(bundle, snapshot, future, output):
    pipeline, columns = bundle["pipeline"], bundle["columns"]
    frame = snapshot[columns]
    log_columns = [name for name in columns if name in bundle["log_columns"]]
    if (frame[log_columns] < 0).any().any():
        raise ValueError("Cột dùng log1p phải không âm.")
    with threadpool_limits(limits=1):
        labels = pipeline.predict(frame)
        transformed = pipeline[:-1].transform(frame)
        boundary_cases(pipeline, frame, labels).to_csv(output / "boundary_cases.csv", index=False)
    metrics = {}
    for name, group in (("ml", labels), ("rfm", snapshot.baseline_segment)):
        rates, prior = bundle["rates"][name]
        profiles, result = score_segments(group, future, rates, prior)
        if 2 <= len(set(group)) < len(group):
            result["silhouette"] = float(silhouette_score(
                transformed, group, sample_size=min(len(group), 2000), random_state=42,
            ))
            result["davies_bouldin"] = float(davies_bouldin_score(transformed, group))
        profiles.to_csv(output / f"{name}_90d.csv")
        metrics[name] = result
    assignments = snapshot[["country", *RFM]].copy()
    assignments["cluster_id"] = labels
    plot_space = transformed if bundle["plot_input"] == "model" else pipeline[:2].transform(frame)
    coordinates = bundle["plot"].transform(plot_space)
    assignments[["pc1", "pc2"]] = coordinates
    assignments.join(future).to_csv(output / "customers.csv")
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")


def train(args):
    if not args.extra or len(set(RFM + args.extra)) < 10 or set(RFM).intersection(args.extra):
        raise ValueError("--extra cần ít nhất bảy tên đặc trưng khác RFM.")
    columns = RFM + list(dict.fromkeys(args.extra))
    log_columns = args.log_columns
    if not set(log_columns).issubset(columns):
        raise ValueError("--log-columns phải là các đặc trưng đã khai báo.")
    training, train_date = read_snapshot(args.train, columns)
    validation, validation_date = read_snapshot(args.validation, columns)
    if train_date + HORIZON > validation_date or validation_date + HORIZON > FINAL_CUTOFF:
        raise ValueError("Hai kỳ phát triển phải theo thứ tự và đủ 90 ngày trước kỳ test.")
    if not 2 <= args.max_k < min(len(training), len(validation)):
        raise ValueError("max-k phải ít nhất 2 và nhỏ hơn số khách của hai snapshot.")
    if (training[log_columns] < 0).any().any() or (validation[log_columns] < 0).any().any():
        raise ValueError("Cột dùng log1p phải không âm. Bỏ khỏi --log-columns nếu giá trị có thể âm.")
    features = {"rfm": RFM, "extended": select_columns(training, columns)}
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    table = compare(training, validation, features, log_columns, args.max_k)
    table.index.name = "candidate"
    table.to_csv(output / "validation_grid.csv")
    eligible = table.loc[table.eligible & table.silhouette.notna()]
    if eligible.empty:
        raise ValueError("Không có ứng viên đủ cụm và đạt tối thiểu 2% khách mỗi cụm trên validation.")
    if args.candidate is not None and args.candidate not in eligible.index:
        raise ValueError("--candidate phải là một ứng viên hợp lệ trong validation_grid.csv.")
    candidate = (
        eligible.sort_values(["silhouette", "davies_bouldin"], ascending=[False, True]).index[0]
        if args.candidate is None else args.candidate
    )
    config = table.loc[candidate, ["feature_set", "algorithm", "scaler", "pca", "k"]].to_dict()
    selected = features[config["feature_set"]]
    pipeline = make_pipeline(config, [name for name in selected if name in log_columns])
    with threadpool_limits(limits=1):
        pipeline.fit(training[selected])
    # Fit the visualization on historical data, independently of model PCA.
    training_space = pipeline[:-1].transform(training[selected])
    if training_space.shape[1] < 2:
        training_space = pipeline[:2].transform(training[selected])
        plot_input = "scaled"
    else:
        plot_input = "model"
    plot = PCA(n_components=2).fit(training_space)
    stability = bootstrap_ari(pipeline, training[selected], validation[selected], args.bootstrap)
    stability.to_csv(output / "bootstrap_ari.csv", index=False)
    transactions = read_transactions(args.transactions)
    if transactions.invoice_date.ge(FINAL_CUTOFF).any():
        raise ValueError("Tệp giao dịch phát triển chứa giao dịch từ mốc test trở đi.")
    train_future = outcomes(transactions, training.index, train_date)
    rates = {
        "ml": fitted_rates(pipeline.predict(training[selected]), train_future.repurchase),
        "rfm": fitted_rates(training.baseline_segment, train_future.repurchase),
    }
    bundle = {
        "pipeline": pipeline, "columns": selected, "config": config, "log_columns": log_columns,
        "plot": plot, "plot_input": plot_input, "rates": rates, "validation_date": validation_date,
    }
    write_evaluation(bundle, validation, outcomes(transactions, validation.index, validation_date), output)
    joblib.dump(bundle, output / "segmentation.joblib")
    summary = {
        **config, "candidate": int(candidate), "columns": selected, "bootstrap_iterations": len(stability),
        "ari_mean": float(stability.ari.mean()), "ari_sd": float(stability.ari.std()),
        "train_date": str(train_date.date()), "validation_date": str(validation_date.date()),
    }
    (output / "selection.json").write_text(json.dumps(summary, indent=2) + "\n")


def final(args):
    bundle = joblib.load(args.model)
    snapshot, cutoff = read_snapshot(args.snapshot, list(dict.fromkeys(RFM + bundle["columns"])))
    if cutoff != FINAL_CUTOFF:
        raise ValueError("Snapshot chính thức phải có mốc 2011-09-10.")
    if bundle["validation_date"] + HORIZON > cutoff:
        raise ValueError("Kỳ validation chồng lấn kỳ kiểm chứng.")
    future = outcomes(read_transactions(args.transactions), snapshot.index, cutoff)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    write_evaluation(bundle, snapshot, future, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    development = commands.add_parser("train", help="So sánh mô hình trên các kỳ lịch sử")
    for flag in ("train", "validation", "transactions", "output"):
        development.add_argument(f"--{flag}", required=True)
    development.add_argument("--extra", nargs="+", required=True)
    development.add_argument("--log-columns", nargs="*", default=RFM)
    development.add_argument("--max-k", type=int, default=6)
    development.add_argument("--candidate", type=int)
    development.add_argument("--bootstrap", type=int, default=20, choices=range(2, 21), metavar="[2-20]")
    development.set_defaults(run=train)
    test = commands.add_parser("final", help="Kiểm chứng 90 ngày với cấu hình đã khóa")
    for flag in ("model", "snapshot", "transactions", "output"):
        test.add_argument(f"--{flag}", required=True)
    test.set_defaults(run=final)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
