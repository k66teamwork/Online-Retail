"""Dashboard for a fitted segmentation and customer-level snapshot uploads."""

import argparse
from importlib import import_module
from io import StringIO
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.validation import read_snapshot


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True, type=Path, help="Thư mục kết quả lệnh train")
    parser.add_argument("--synthetic", action="store_true", help="Hiện thông báo dữ liệu giả lập")
    parser.add_argument("--customers", type=Path, help="Bảng customers.csv dùng để hiển thị")
    parser.add_argument("--profiles", type=Path, help="CSV chứa cluster_id, name, action")
    parser.add_argument("--invoice-adapter", help="Mô-đun Python tin cậy cung cấp build_snapshot")
    args = parser.parse_args()
    st.set_page_config(page_title="Phân khúc khách hàng ML04", layout="wide")
    st.title("Phân khúc khách hàng")
    if args.synthetic:
        st.warning("Dữ liệu giả lập (synthetic). Mô hình và số liệu chỉ dùng để minh họa chức năng dashboard.")
    bundle = joblib.load(args.run / "segmentation.joblib")
    customers = pd.read_csv(args.customers or args.run / "customers.csv", dtype={"customer_id": "string"})
    if args.profiles:
        profiles = pd.read_csv(args.profiles).set_index("cluster_id")
    else:
        profiles = pd.DataFrame(columns=["name", "action"])
    countries = sorted(customers.country.unique())
    selected = st.multiselect("Quốc gia", countries)
    visible = customers.loc[customers.country.isin(selected)] if selected else customers
    segments = st.multiselect("Phân khúc", sorted(visible.cluster_id.unique()))
    if segments:
        visible = visible.loc[visible.cluster_id.isin(segments)]
    st.metric("Khách hàng", len(visible))
    st.scatter_chart(visible.assign(cluster=visible.cluster_id.astype(str)), x="pc1", y="pc2", color="cluster")
    groups = visible.groupby("cluster_id").agg(
        customers=("customer_id", "size"), median_recency=("recency", "median"),
        median_frequency=("frequency", "median"), median_monetary=("monetary", "median"),
    )
    st.dataframe(groups.join(profiles))
    st.download_button(
        "Xuất danh sách khách theo bộ lọc", visible.to_csv(index=False),
        "customers.csv", "text/csv",
    )

    mode = "Đặc trưng khách hàng"
    if args.invoice_adapter:
        mode = st.radio("Loại dữ liệu", ["Đặc trưng khách hàng", "Hóa đơn"])
    cutoff = st.date_input("Mốc tạo đặc trưng") if mode == "Hóa đơn" else None
    upload = st.file_uploader("Tải tệp CSV", type="csv")
    lookup = visible
    if upload is not None:
        try:
            source = upload
            if cutoff is not None:
                adapter = import_module(args.invoice_adapter)
                invoices = pd.read_csv(upload, dtype={"Customer ID": "string", "Invoice": "string"})
                generated = adapter.build_snapshot(invoices, pd.Timestamp(cutoff))
                source = StringIO(generated.to_csv(index=False))
            snapshot, _ = read_snapshot(source, bundle["columns"], baseline=False)
            log_columns = list(set(bundle["log_columns"]) & set(bundle["columns"]))
            if (snapshot[log_columns] < 0).any().any():
                raise ValueError("Cột dùng log1p không được âm.")
            labels = bundle["pipeline"].predict(snapshot[bundle["columns"]])
            lookup = snapshot.assign(cluster_id=labels).reset_index()
            st.dataframe(lookup[["customer_id", "country", "cluster_id"]].join(profiles, on="cluster_id"))
        except (ValueError, TypeError) as error:
            st.error(str(error))
    customer_id = st.text_input("Mã khách")
    if customer_id:
        matches = lookup.loc[lookup.customer_id == customer_id.strip()]
        if matches.empty:
            st.info("Không tìm thấy khách trong bảng đang tra cứu.")
        else:
            st.dataframe(matches[["customer_id", "country", "cluster_id"]].join(profiles, on="cluster_id"))


if __name__ == "__main__":
    main()
