# Nhóm 8 · Kiểm tra ML04 ngày 22/12/2026

Căn cứ vào bản RAR, ZIP và các nhánh GitHub trước khi tổng hợp. Phân công theo đề xuất trang 3. Tác giả Git quan sát được là Codex và k66teamwork, cần từng người tự commit phần mình thực hiện để xác minh đóng góp.

| Mốc | Người 1 | Người 2 | Kết luận về sản phẩm |
|---|---|---|---|
| 1 | Hai sheet, từ điển, thống kê | Có script tải, kho Git và thiết kế kiểm chứng | Đủ tài liệu chính khi tính cả PDF 3 trang trên main. RAR thiếu PDF. |
| 2 | Bước 1–3 có EDA, log, P95, RFM, 13 biến, lọc Pearson và PCA. Bổ sung nhận định và quyết định cho từng hình, nhất là phân phối và quan hệ. | Có mốc test. ZIP thiếu validation độc lập và lý do chọn đầy đủ chỉ số. Mục 2.5 mới bổ sung kế hoạch theo nhánh người 2. | Cần chạy lại bản ghép và rà soát diễn giải. |
| 3 | Bước 4 cần chấm ngũ phân vị RFM thành 5–6 nhóm, xuất baseline_segment và đặc trưng theo từng mốc. | Có mã K-Means, Ward, GMM và bootstrap. Cần chạy trên UCI, ghi ngân sách thực, Elbow, BIC, Silhouette, DB và giải thích chọn K. | Chưa đủ 03_models có kết quả thật và 5 slide. Cùng trình bày trực tiếp. |
| 4 · 30/12 | Bước 7 đặt tên, quy mô, hành vi và chiến dịch mỗi nhóm. | Bước 5–7 khóa mô hình, ARI 20 lần, bảng 90 ngày, hai kiểm định và đối chiếu baseline. Hoàn thiện dashboard thật, hỗ trợ hóa đơn qua adapter. | Cùng kiểm tra Silhouette âm, hạn chế, độ trôi, lịch phân cụm lại và chạy thử máy khác. |

## Điều kiện để báo cáo kết quả

- K-Means K=4 với ba bộ đầu vào là so sánh đặc trưng. RFM số chưa có quy tắc phân nhóm thủ công.
- Kỳ test đã lộ thống kê chung 43,51% ở bản ZIP. Công bố giới hạn, tránh dùng số đó để chọn cấu hình. Các mốc 01/12/2010 và 15/03/2011 là đề xuất theo mã nguồn. Chốt thống nhất trước khi xuất dữ liệu, kiểm tra đủ 90 ngày mỗi kỳ.
- Lần chạy thử dữ liệu giả lập sinh 120 cấu hình và 20 lượt bootstrap. Đánh giá UCI cần có dữ liệu thật theo hợp đồng trong src/README.md. Thử tra mã khách, PCA, lọc quốc gia, xuất CSV, chân dung và hành động.
- Cuối kỳ tập hợp PDF 15–25 trang có khai báo AI, Git, hướng dẫn dữ liệu CC BY 4.0, notebook đã chạy, mô hình hoặc link, demo và video 2–3 phút, 10–15 slide, README. Codex hỗ trợ tổng hợp kho, tách notebook và kiểm tra bằng dữ liệu giả lập.
