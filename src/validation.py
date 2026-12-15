"""Read handoff files and measure 90-day outcomes without using them as features."""

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, kruskal
from sklearn.metrics import roc_auc_score


RFM = ["recency", "frequency", "monetary"]
FINAL_CUTOFF = pd.Timestamp("2011-09-10")
HORIZON = pd.Timedelta(days=90)


def read_snapshot(path, columns, *, baseline=True):
    frame = pd.read_csv(path, dtype={"customer_id": "string", "country": "string", "baseline_segment": "string"})
    required = {"customer_id", "country", "snapshot_date", *columns}
    if baseline:
        required.add("baseline_segment")
    missing = required - set(frame)
    if missing:
        raise ValueError(f"Thiếu cột: {', '.join(sorted(missing))}")
    if frame.empty or frame.customer_id.isna().any() or frame.customer_id.duplicated().any():
        raise ValueError("Cần một dòng cho mỗi mã khách hợp lệ và duy nhất.")
    if frame.country.isna().any() or (baseline and frame.baseline_segment.isna().any()):
        raise ValueError("country và baseline_segment (khi bắt buộc) phải có giá trị.")
    dates = pd.to_datetime(frame.snapshot_date, format="%Y-%m-%d", errors="raise")
    if dates.isna().any() or dates.nunique() != 1:
        raise ValueError("Mỗi tệp cần đúng một snapshot_date hợp lệ.")
    frame[columns] = frame[columns].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(frame[columns].to_numpy()).all():
        raise ValueError("Đặc trưng phải hữu hạn và đã xử lý giá trị thiếu.")
    return frame.set_index("customer_id"), dates.iloc[0]


def read_transactions(path):
    frame = pd.read_csv(path, dtype={"customer_id": "string", "is_purchase": "Int64"})
    required = {"customer_id", "invoice_date", "line_amount_gbp", "is_purchase"}
    missing = required - set(frame)
    if missing:
        raise ValueError(f"Thiếu cột giao dịch: {', '.join(sorted(missing))}")
    frame["invoice_date"] = pd.to_datetime(frame.invoice_date, format="mixed", errors="raise")
    frame["line_amount_gbp"] = pd.to_numeric(frame.line_amount_gbp, errors="raise")
    if frame[["customer_id", "invoice_date"]].isna().any().any() or not frame.is_purchase.isin([0, 1]).all():
        raise ValueError("Giao dịch phải có mã, ngày và is_purchase bằng 0 hoặc 1.")
    if not np.isfinite(frame.line_amount_gbp).all():
        raise ValueError("line_amount_gbp phải hữu hạn.")
    return frame


def outcomes(transactions, customers, cutoff):
    window = transactions.loc[
        transactions.invoice_date.ge(cutoff) & transactions.invoice_date.lt(cutoff + HORIZON)
    ]
    summary = window.groupby("customer_id").agg(
        repurchase=("is_purchase", "max"), revenue_gbp=("line_amount_gbp", "sum"),
    )
    return summary.reindex(customers, fill_value=0)


def fitted_rates(labels, repurchase):
    table = pd.DataFrame({"segment": np.asarray(labels), "repurchase": repurchase.to_numpy()})
    groups = table.groupby("segment").repurchase.agg(["sum", "count"])
    prior = float(table.repurchase.mean())
    # Smooth small groups with one pseudo-observation at the overall train rate.
    return (groups["sum"] + prior).div(groups["count"] + 1).to_dict(), prior


def score_segments(labels, future, rates, prior):
    data = future.assign(segment=np.asarray(labels))
    profiles = data.groupby("segment").agg(
        customers=("repurchase", "size"), repurchase_rate=("repurchase", "mean"),
        median_revenue_gbp=("revenue_gbp", "median"),
    )
    scores = data.segment.map(rates).fillna(prior)
    crosstab = pd.crosstab(data.segment, data.repurchase)
    chi_p, sparse = None, None
    if min(crosstab.shape) >= 2:
        chi = chi2_contingency(crosstab)
        chi_p, sparse = float(chi.pvalue), bool((chi.expected_freq < 5).any())
    kw_p = None
    if len(profiles) >= 2 and data.revenue_gbp.nunique() >= 2:
        vectors = [part.revenue_gbp.to_numpy() for _, part in data.groupby("segment")]
        kw_p = float(kruskal(*vectors).pvalue)
    metrics = {
        "roc_auc": float(roc_auc_score(data.repurchase, scores)) if data.repurchase.nunique() == 2 else None,
        "chi_square_p": chi_p,
        "chi_square_expected_below_5": sparse,
        "kruskal_wallis_p": kw_p,
        "repurchase_gap": float(profiles.repurchase_rate.max() - profiles.repurchase_rate.min()),
    }
    return profiles, metrics
