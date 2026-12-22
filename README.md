# Online-Retail · ML04

Phân khúc khách hàng bán lẻ trực tuyến và kiểm chứng giá trị của phân khúc.

## Cài đặt và tải dữ liệu

Dùng Python 3.11 trở lên. Từ thư mục gốc của kho, chạy:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python data/tai_du_lieu.py
```

Trên Windows PowerShell, dùng `.venv\Scripts\Activate.ps1` để kích hoạt môi trường. Nếu chỉ cần tải dữ liệu, chạy trực tiếp script bằng Python. [Nguồn, từ điển và mẫu dữ liệu](data/README.md)

## Cấu trúc kho

| Thư mục | Nội dung |
|---|---|
| [data/](data/) | Script tải, mã băm, từ điển và mẫu |
| [notebooks/](notebooks/) | Khung EDA, đặc trưng, mô hình và phân tích lỗi |
| [src/](src/) | Tiền xử lý, đặc trưng, huấn luyện và đánh giá |
| [models/](models/) | Mô hình đã huấn luyện hoặc liên kết tải |
| [app/](app/) | Ứng dụng demo |
| [reports/](reports/) | Báo cáo, slide và hình ảnh |

## Mốc 1

[Đề xuất dự án ML04 (PDF)](reports/ML04-Moc-1.pdf)

## Thành viên 2

[Cách chạy thực nghiệm, dashboard và danh sách file/cột cần bàn giao](src/README.md)

## Demo Cloudflare

[Đóng gói và triển khai bản Streamlit dùng dữ liệu giả lập](deploy/README.md).

## Mốc 2 đến Mốc 4

[Bảng kiểm theo người và mốc](reports/tien_do.md) · [Từ điển](data/tu_dien_du_lieu.md) · [Kiểm tra dữ liệu](reports/kiem_tra_du_lieu.json)

Sau khi tải Excel, chạy `python -m jupyterlab` từ gốc kho. Mở notebooks/01_eda.ipynb để xem EDA và mục 2.5. Để chạy cả quy trình khảo sát, mở notebooks/02_features.ipynb và chạy tất cả từ thư mục notebooks, ô đầu gọi lại 01_eda. Đầu ra lưu sẵn từ bản khảo sát của nhóm. Kết quả so sánh chính thức sẽ nằm trong 03_models, phân tích lỗi trong 04_error_analysis.

Dùng CPU, RAM 8 GB, Python 3.11. Có thể lưu bảng đã thống nhất kiểu dữ liệu vào data/raw dạng Parquet để tiết kiệm thời gian đọc. Dashboard hiện dùng Streamlit với biểu đồ tích hợp. Sau khi chạy phần tạo dữ liệu giả lập và lệnh train trong src/README.md, chạy

```bash
python -m streamlit run app/dashboard.py -- --run data/raw/demo-member2/development
```

Mở http://localhost:8501. Khi bảo vệ thay đường dẫn bằng thư mục kết quả thực và truyền bảng chân dung theo hướng dẫn trong src/README.md.
