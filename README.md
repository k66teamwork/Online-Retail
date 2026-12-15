# Online-Retail · ML04

Phân khúc khách hàng bán lẻ trực tuyến và kiểm chứng giá trị của phân khúc.

## Bản bàn giao Mốc 1

Tuần 1 bàn giao đề xuất 2–3 trang, bằng chứng tải dữ liệu, từ điển, phân công và kho Git. Các notebook và thư mục dành cho mô hình/demo ở bản này mới có khung.

- [Đề xuất dự án 3 trang](reports/ML04-Moc-1.pdf)
- [Danh sách toàn bộ tệp và phân công hai thành viên](moc-1/README.md)

## Tải và kiểm tra dữ liệu

Từ thư mục gốc của kho, chạy:

```bash
python3 data/tai_du_lieu.py
```

Script chỉ dùng thư viện chuẩn Python. Nó tải Online Retail II từ UCI, kiểm tra SHA-256 và lưu workbook vào `data/raw/online_retail_II.xlsx`. Thư mục này được Git bỏ qua. [Nguồn, giấy phép, từ điển và mẫu dữ liệu](data/README.md)

Để chuẩn bị thư viện cho các notebook ở mốc sau, dùng Python 3.11 trở lên:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Trên Windows PowerShell, kích hoạt bằng `.venv/Scripts/Activate.ps1`.

## Cấu trúc kho

| Thư mục | Nội dung |
|---|---|
| [data/](data/) | Script tải, mã băm, từ điển và mẫu |
| [notebooks/](notebooks/) | Khung EDA, đặc trưng, mô hình và phân tích lỗi |
| [src/](src/) | Tiền xử lý, đặc trưng, huấn luyện và đánh giá |
| [models/](models/) | Mô hình đã huấn luyện hoặc liên kết tải |
| [app/](app/) | Ứng dụng demo |
| [reports/](reports/) | Báo cáo, slide và hình ảnh |
