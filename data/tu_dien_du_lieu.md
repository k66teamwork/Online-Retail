# Từ điển dữ liệu Online Retail II

Đơn vị quan sát là **một dòng hàng trên hóa đơn**. Một hóa đơn có thể có nhiều dòng. Đầu vào dùng cả hai sheet trong workbook gốc. Tên cột dưới đây khớp với Excel.

| Cột gốc | Kiểu dùng trong dự án | Ý nghĩa | Kiểm tra dự kiến |
|---|---|---|---|
| `Invoice` | Chuỗi định danh | Mã hóa đơn. Tiền tố `C` biểu thị hóa đơn hủy. | Giữ dạng chuỗi, thống kê đơn hủy và phân biệt hóa đơn với dòng hàng. |
| `StockCode` | Chuỗi định danh | Mã mặt hàng hoặc mã nghiệp vụ. | Rà soát mã phí và mã điều chỉnh, ví dụ `POST` hoặc `M`. |
| `Description` | Văn bản | Mô tả mặt hàng. | Đếm ô trống và kiểm tra khác biệt mô tả theo mã hàng. |
| `Quantity` | Số nguyên | Số lượng trên dòng hóa đơn, có thể âm với giao dịch hủy hoặc điều chỉnh. | Thống kê số lượng bằng 0, số lượng âm và kiểm tra cùng `Invoice`. |
| `InvoiceDate` | Ngày giờ | Thời điểm của hóa đơn. | Đọc theo giá trị ngày giờ Excel, kiểm tra phạm vi và cắt dữ liệu theo thời gian. |
| `Price` | Số thực, GBP | Đơn giá một đơn vị hàng tính bằng bảng Anh. | Thống kê giá bằng 0, giá âm và ngoại lệ. |
| `Customer ID` | Chuỗi định danh, có thể thiếu | Mã khách hàng dùng để gom giao dịch về một hồ sơ. | Đếm mã thiếu. Khi tạo hồ sơ, xử lý theo quy tắc ghi rõ và lưu số dòng bị loại. |
| `Country` | Chuỗi phân loại | Quốc gia của khách hàng. | Kiểm tra giá trị lạ, dùng để phân tích và lọc dashboard. |

`InvoiceNo`, `UnitPrice` và `CustomerID` là tên UCI dùng trong mô tả cho `Invoice`, `Price` và `Customer ID`.

## Các biến dẫn xuất dự kiến

| Biến | Định nghĩa dự kiến |
|---|---|
| Thành tiền dòng | `Quantity × Price`, áp dụng cho dòng giao dịch theo quy tắc làm sạch đã công bố. |
| Recency (R) | Số ngày từ lần mua hợp lệ gần nhất đến mốc cắt. |
| Frequency (F) | Số hóa đơn mua hợp lệ khác nhau của khách trong giai đoạn lịch sử. |
| Monetary (M) | Tổng thành tiền mua hợp lệ của khách trong giai đoạn lịch sử, tính bằng GBP. |
| Mua lại trong 90 ngày | Có ít nhất một hóa đơn mua hợp lệ trong cửa sổ tương lai. Chỉ dùng để đánh giá. |
| Doanh thu trong 90 ngày | Tổng thành tiền mua hợp lệ trong cửa sổ tương lai. Khách không mua lại nhận 0 GBP theo định nghĩa doanh thu mua hợp lệ. |

Nguồn: [Online Retail II, UCI ID 502](https://archive.ics.uci.edu/dataset/502/online+retail+ii).
