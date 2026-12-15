# Online-Retail · ML04

Phân khúc khách hàng bán lẻ trực tuyến và kiểm chứng giá trị của phân khúc.

## Bản bàn giao Mốc 1

Tuần 1 bàn giao đề xuất 2–3 trang, bằng chứng tải dữ liệu, từ điển, phân công và kho Git.

- [Đề xuất dự án 3 trang](reports/ML04-Moc-1.pdf)
- [Danh sách toàn bộ tệp và phân công hai thành viên](moc-1/README.md)

## Tải và kiểm tra dữ liệu

Từ thư mục gốc của kho, chạy:

```bash
python3 data/tai_du_lieu.py
```

Script chỉ dùng thư viện chuẩn Python. Nó tải Online Retail II từ UCI, kiểm tra SHA-256 và lưu workbook vào `data/raw/online_retail_II.xlsx`. Thư mục này được Git bỏ qua. [Nguồn, giấy phép, từ điển và mẫu dữ liệu](data/README.md)
