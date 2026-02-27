# Tool Tạo Ảnh AI

Tool tạo ảnh tự động sử dụng AI (Imagen hoặc API tương tự)

## Cài đặt

```bash
pip install -r requirements.txt
```

## Cấu hình

1. Mở file `config.py`
2. Thay thế `YOUR_SESSION_TOKEN_HERE` bằng session token của bạn

## Sử dụng

```bash
python main.py
```

## Tính năng

- Tạo nhiều ảnh từ prompts
- Quản lý dự án
- Xem preview ảnh
- Lưu và tải dự án
- Theo dõi trạng thái tạo ảnh

## Hướng dẫn

1. Tạo dự án mới
2. Nhập prompts (mỗi dòng 1 prompt)
3. Nhấn START để bắt đầu tạo ảnh
4. Ảnh sẽ được lưu trong thư mục `projects/[tên_dự_án]/images/`
