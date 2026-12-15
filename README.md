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
