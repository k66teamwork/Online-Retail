# Kiểm kê tệp Mốc 1 · ML04

Bản bàn giao dành cho nhóm hai người. Cột phụ trách ghi người chịu trách nhiệm rà soát và bàn giao. Tác giả commit được ghi riêng trong lịch sử Git.

| Tệp | Phụ trách | Nội dung ở Mốc 1 |
|---|---|---|
| [data/tai_du_lieu.py](../data/tai_du_lieu.py) | Người 1 | Tải workbook gốc và kiểm tra SHA-256. |
| [data/sha256.txt](../data/sha256.txt) | Người 1 | Mã SHA-256 của workbook gốc. |
| [data/tu_dien.csv](../data/tu_dien.csv) | Người 1 | Từ điển tám cột hóa đơn. |
| [data/mau_giao_dich.csv](../data/mau_giao_dich.csv) | Người 1 | 20 giao dịch mẫu, 10 dòng đầu của mỗi sheet. |
| [data/README.md](../data/README.md) | Người 1 | Nguồn UCI, giấy phép và hướng dẫn tải. |
| [notebooks/01_eda.ipynb](../notebooks/01_eda.ipynb) | Người 1 | Khung EDA cho Mốc 2. |
| [notebooks/02_features.ipynb](../notebooks/02_features.ipynb) | Người 1 | Khung tạo đặc trưng. |
| [.gitignore](../.gitignore) | Người 2 | Bỏ qua dữ liệu tải về và tệp môi trường. |
| [requirements.txt](../requirements.txt) | Người 2 | Phiên bản thư viện dự kiến cho notebook. |
| [notebooks/03_models.ipynb](../notebooks/03_models.ipynb) | Người 2 | Khung thực nghiệm mô hình cho mốc sau. |
| [notebooks/04_error_analysis.ipynb](../notebooks/04_error_analysis.ipynb) | Người 2 | Khung phân tích lỗi cho mốc sau. |
| [models/README.md](../models/README.md) | Người 2 | Mô tả nơi lưu mô hình. |
| [app/README.md](../app/README.md) | Người 2 | Mô tả nơi lưu mã demo. |
| [README.md](../README.md) | Cả hai | Trang chính. Người 1 xác nhận dữ liệu, Người 2 rà lệnh và liên kết Git. |
| [reports/ML04-Moc-1.pdf](../reports/ML04-Moc-1.pdf) | Cả hai | Đề xuất ba trang. Người 1 phụ trách bài toán và dữ liệu, Người 2 phụ trách phương án kiểm chứng và bàn giao. |
| [src/README.md](../src/README.md) | Cả hai | Khung thư mục mã xử lý và mô hình. |
| [LICENSE](../LICENSE) | Kho dự án | Giấy phép mã nguồn có sẵn. Giấy phép dữ liệu nằm ở data/README.md. |
| [moc-1/README.md](README.md) | Cả hai | Bảng kiểm kê và phân công này. |

Các dòng ghi “khung” là phần chuẩn bị cho mốc sau. Đề xuất Mốc 1 là bản PDF 3 trang. Báo cáo 15–25 trang, notebook đã chạy, mô hình, ứng dụng và video, slide là sản phẩm ở các mốc sau. Các commit chuẩn bị bản bàn giao được ghi dưới tác giả thực tế, gồm tài khoản kho và Codex. Đề cương yêu cầu từng người tự commit phần mình thực hiện để lịch sử thể hiện đóng góp cá nhân.

Ghi nhận AI: Codex hỗ trợ soạn đề xuất, viết script tải, trích mẫu và lập bảng kiểm kê.
