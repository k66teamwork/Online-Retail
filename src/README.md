# Thành viên 2 · Phân cụm và kiểm chứng

## Checklist trước khi chạy và nộp

- [ ] Chạy lại theo README trong môi trường sạch.
- [ ] Chốt các cửa sổ thời gian. Mọi phép khớp chỉ dùng train. Chỉ chạy kiểm chứng chính thức một lần sau khi chốt phương án.
- [ ] Truy được số liệu báo cáo về bảng kết quả và notebook. Giữ RFM thủ công trong bảng so sánh.
- [ ] Kiểm tra khách ở ranh giới, cụm ít khách, thay đổi hành vi theo thời gian và giới hạn dữ liệu quan sát.
- [ ] Thử demo với dữ liệu mới và lưu video dự phòng.
- [ ] Ghi nguồn, giấy phép dữ liệu, AI, mã tham khảo và phân công. Giữ dữ liệu lớn ngoài Git.
- [ ] Hai thành viên giải thích được lựa chọn K, tác dụng của log1p và ảnh hưởng của hóa đơn hủy lên F và M.

## Người 1 bàn giao cho Người 2

Đường dẫn dưới đây là tên gợi ý. Lưu đầu vào thật và đầu ra chứa dữ liệu khách ngoài Git, chẳng hạn trong `data/raw/ml04/`.

| Tệp | Cột bắt buộc và quy tắc | Việc sẽ chạy sau bàn giao |
|---|---|---|
| `train_features.csv`, `validation_features.csv`, `test_features.csv` | `customer_id` (chuỗi, duy nhất trong mỗi tệp), `country`, `snapshot_date` (một ngày YYYY-MM-DD cho cả tệp), `recency`, `frequency`, `monetary`, `baseline_segment` và ít nhất 7 cột số bổ sung. Đặc trưng hữu hạn. Dùng giao dịch trước ngày snapshot. | So sánh mô hình, chấm baseline, tạo hồ sơ cụm và chấm test. |
| `development_transactions.csv`, `test_transactions.csv` | `customer_id`, `invoice_date` (ngày hoặc ngày giờ), `line_amount_gbp` (giá trị dòng có dấu theo chính sách xử lý hủy/hoàn), `is_purchase` (1 cho dòng thuộc đơn mua hợp lệ, 0 cho hủy/hoàn và dòng khác được giữ). Khử trùng trước khi giao. Cung cấp dữ liệu đủ 90 ngày cho mỗi kỳ. | Tạo nhãn mua lại và doanh thu. Gộp dòng theo khách, giữ khách không có giao dịch với kết quả bằng 0. |
| `cleaning_log.csv` và tài liệu đặc trưng | Gợi ý cột log `step`, `rows_before`, `rows_after`, `reason`. Nêu rõ cách xử lý dòng phí, hủy/hoàn, khách bán buôn, khách một đơn, công thức và đơn vị từng đặc trưng. Lưu ngưỡng và quy tắc gán 5–6 nhóm RFM đã xác định từ train. | Đối chiếu chất lượng, diễn giải kết quả và tái lập. |
| Mô-đun `src.invoice_features` | Hàm `build_snapshot(invoices: pd.DataFrame, cutoff: pd.Timestamp) -> pd.DataFrame`. Nhận cột hóa đơn gốc `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, `Country`. Trả các cột snapshot phía trên trừ `baseline_segment`. Lọc thời gian và áp dụng cùng quy tắc làm sạch/tạo đặc trưng như khi huấn luyện. | Bật luồng CSV hóa đơn mới trong dashboard. |
| `cluster_profiles.csv` | `cluster_id`, `name`, `action`. Dùng ID từ mô hình đã khóa. | Hiển thị tên và hành động cụ thể khi tra khách. |

Tên 7 đặc trưng dùng trong ví dụ là `avg_order_value`, `avg_days_between_orders`, `unique_products`, `cancel_rate`, `q4_purchase_share`, `tenure_days`, `avg_units_per_order`. Có thể thống nhất tên khác qua `--extra`. Chỉ khai báo cột không âm trong `--log-columns`. Ngưỡng mặc định áp dụng log1p cho RFM. Nếu monetary có thể âm, truyền danh sách các cột không âm phù hợp.

Mốc test cố định **10/09/2011**, cửa sổ **[10/09/2011, 09/12/2011)**. Ví dụ, dùng **01/12/2010** làm mốc train và **15/03/2011** làm mốc validation. Mỗi cửa sổ 90 ngày kết thúc trước hoặc đúng ngày bắt đầu kỳ kế tiếp. Hai người có thể chốt mốc lịch sử khác nếu có đủ dữ liệu. Tách giao dịch kỳ test khỏi file phát triển. Script kiểm tra mốc snapshot, còn Người 1 cần xác nhận đặc trưng chỉ dùng giao dịch quá khứ và các cửa sổ kết quả đủ ngày.

## Chạy thử bằng dữ liệu giả lập

Từ thư mục gốc, sau khi cài `requirements.txt`:

```bash
python -m src.demo_fixture data/raw/demo-member2
python -m src.member2 train \
  --train data/raw/demo-member2/train_features.csv \
  --validation data/raw/demo-member2/validation_features.csv \
  --transactions data/raw/demo-member2/development_transactions.csv \
  --extra avg_order_value avg_days_between_orders unique_products cancel_rate q4_purchase_share tenure_days avg_units_per_order \
  --output data/raw/demo-member2/development
python -m src.member2 final \
  --model data/raw/demo-member2/development/segmentation.joblib \
  --snapshot data/raw/demo-member2/test_features.csv \
  --transactions data/raw/demo-member2/test_transactions.csv \
  --output data/raw/demo-member2/final
python -m streamlit run app/dashboard.py -- --run data/raw/demo-member2/development
```

Thay đường dẫn giả lập bằng tệp thật khi nhận đủ bàn giao. Dùng `--customers <đường dẫn customers.csv>` để hiển thị snapshot khác. Dùng `--profiles <đường dẫn cluster_profiles.csv>` để hiển thị chân dung và hành động. Sau khi nhận mô-đun tạo đặc trưng, dùng thêm `--invoice-adapter src.invoice_features` để hỗ trợ tải CSV hóa đơn. Chỉ nạp mô hình joblib do nhóm tạo và mô-đun Python của nhóm.

## Đọc kết quả và bàn giao ngược

- **`validation_grid.csv`** có ngân sách thử đầy đủ: hai bộ đặc trưng × ba thuật toán × hai scaler × hai chế độ PCA × các giá trị K. Mặc định thử K=2–6. Cột inertia hỗ trợ Elbow K-means. So sánh BIC của Gaussian Mixture trong cùng không gian đặc trưng. Cột RFM dùng nhãn baseline của Người 1 trong cùng không gian với ứng viên.
- **`selection.json`** ghi ứng viên, đặc trưng và ARI. Lựa chọn tự động là gợi ý kỹ thuật dựa trên Silhouette, Davies–Bouldin và tỷ trọng cụm tối thiểu 2% trên validation. Hai người kiểm tra Elbow, BIC và khả năng hành động, rồi dùng `--candidate` nếu chọn ứng viên khác. Giải thích và khóa ứng viên trước khi chạy `final`.
- **`bootstrap_ari.csv`** ghi 20 lần lấy mẫu có hoàn lại từ train theo mặc định. Mọi lần refit gán nhãn trên cùng snapshot validation. Ward học cụm phân cấp trên train và dùng tâm cụm để gán khách ngoài mẫu.
- **`ml_90d.csv`, `rfm_90d.csv`, `metrics.json`** báo cáo quy mô, tỷ lệ mua lại, doanh thu trung vị, ROC-AUC và kiểm định. ROC-AUC dùng điểm là tỷ lệ mua lại theo nhóm đã học ở kỳ train. Nếu nhóm hiếm có tần số kỳ vọng dưới 5, kết quả đánh dấu để nhóm thận trọng khi đọc Chi-square.
- **`customers.csv` và `boundary_cases.csv`** là đầu ra gửi Người 1. Bảng khách có nhãn, RFM, tọa độ PCA và kết quả 90 ngày. Bảng ranh giới ghi khách có Silhouette âm trong mẫu tối đa 2.000 khách. Dùng các bảng này để viết chân dung rồi giao lại `cluster_profiles.csv`.

Các số liệu của bộ giả lập dùng để thử chức năng. Báo cáo ML04, chân dung theo cụm thật và video demo chính thức thực hiện sau khi có dữ liệu bàn giao.
