# Demo Streamlit trên Cloudflare

Bản demo huấn luyện mô hình từ dữ liệu giả lập trong lúc build Docker. Docker chỉ nhận mã Python cần chạy và danh sách thư viện. Dashboard hiển thị thông báo dữ liệu giả lập.

## Kiểm tra Docker

```bash
docker build -t ml04-streamlit-demo .
docker run --rm -p 8501:8501 ml04-streamlit-demo
```

Mở `http://localhost:8501` để kiểm tra bản build. Endpoint sức khỏe là `/_stcore/health`.

## Triển khai

Cloudflare Containers cần tài khoản **Workers Paid** và quyền triển khai Worker, Durable Objects và Containers. Dùng Node.js 24 và Docker đang chạy. Sau khi đăng nhập Cloudflare CLI bằng tài khoản có quyền, chạy từ thư mục gốc:

```bash
npm ci
npx cf auth login
npm run deploy
```

Dùng URL `workers.dev` Cloudflare trả về. Kiểm tra trang chính, thông báo dữ liệu giả lập, tra mã `DEMO-0000`, lọc quốc gia và tải danh sách khách. Worker giữ một instance phục vụ demo và cho container ngủ sau 5 phút không hoạt động.
