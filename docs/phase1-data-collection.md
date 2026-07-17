# Phase 1 — Data Collection

## Câu hỏi kinh doanh

Ngày 26/12/2025, Zalo áp đặt điều khoản dịch vụ mới: người dùng phải đồng ý
chia sẻ dữ liệu cá nhân hoặc bị xóa tài khoản sau 45 ngày. Báo chí xác nhận
Zalo tụt khỏi Top 200 Google Play và bị phạt hành chính. Câu hỏi đặt ra:
**điều khoản mới này có thực sự làm giảm đánh giá (rating) của người dùng
trên Google Play hay không — và giảm bao nhiêu?**

Nếu chỉ nhìn "rating Zalo giảm sau ngày 26/12" thì chưa đủ — rating có thể
giảm vì lý do khác (mùa lễ Tết, xu hướng chung của thị trường app...). Cần
so sánh với các app khác **không có sự kiện tương tự cùng thời điểm** để
tách phần thay đổi do chính điều khoản mới gây ra.

## App được chọn

| App | Package ID | Vai trò | Vì sao |
|---|---|---|---|
| Zalo | `com.zing.zalo` | **Treatment** (bị tác động) | App có sự kiện đang phân tích |
| Telegram | `org.telegram.messenger` | **Control chính** | App nhắn tin, không bị nêu tên là điểm đến của làn sóng rời Zalo → đối chứng "sạch" hơn |
| WhatsApp | `com.whatsapp` | Control phụ (beneficiary) | Được báo chí xác nhận hưởng lợi trực tiếp từ vụ Zalo — dùng để minh họa, không dùng để tính p-value |
| Viber | `com.viber.voip` | Control phụ (beneficiary) | Tương tự WhatsApp |

Đã kiểm tra thủ công: `google_play_scraper.app()` trả về đúng cả 4 app,
Zalo hiện có điểm trung bình toàn thời gian chỉ **2.35/5** trên 2.5 triệu
lượt đánh giá — dấu hiệu cho thấy sự kiện này để lại tác động rất rõ, đủ
lớn để phân tích thống kê phát hiện ra được (khác với 1 update bình
thường, thường không đủ tín hiệu).

## Cách scrape hoạt động (`scripts/01_scrape_reviews.py`)

### Vấn đề: Google Play không cho lọc review theo khoảng ngày trực tiếp

Thư viện `google_play_scraper` chỉ cho lấy review theo **trang** (page),
sắp xếp mới nhất trước, mỗi trang trả về 1 `continuation_token` để lấy
trang tiếp theo — giống kiểu "cuộn xuống thêm" trên app thật. Không có
tham số kiểu `start_date=... end_date=...`.

### Giải pháp: tự cuộn tới khi vượt qua ngày cần, rồi lọc lại

```
Trang 1 (mới nhất)  →  Trang 2  →  Trang 3  →  ...  →  dừng khi review CŨ NHẤT
                                                         trong trang đã vượt qua
                                                         WINDOW_START (26/10/2025)
```

Hàm `fetch_reviews_in_window()` làm đúng việc này: lặp lấy từng trang 200
review, nối vào danh sách, kiểm tra ngày cũ nhất trong trang vừa lấy — nếu
đã cũ hơn mốc bắt đầu cửa sổ (60 ngày trước sự kiện), dừng lại. Sau đó lọc
lần cuối để chỉ giữ đúng review nằm trong khung `[26/10/2025, 24/02/2026]`
(60 ngày trước/sau ngày 26/12/2025).

Có `time.sleep(0.5)` giữa mỗi trang — không phải để "nhanh hơn" mà ngược
lại, để **không gửi request dồn dập** dễ bị Google Play chặn tạm thời.

### Vì sao lọc theo `country='vn'`?

Cả 4 app đều là app toàn cầu (đặc biệt WhatsApp/Telegram), nhưng vụ Zalo là
sự kiện riêng của thị trường Việt Nam. Nếu lấy review toàn cầu của
WhatsApp/Telegram, phần lớn sẽ không liên quan gì đến người dùng VN, làm
sai lệch so sánh. Lọc `country='vn'` đảm bảo **tất cả 4 app đều chỉ tính
review từ người dùng Việt Nam** — mới so sánh táo với táo được.

### Output

- `data/raw/{app}.csv` — dữ liệu thô từng app, giữ nguyên mọi cột thư viện trả về (phòng khi cần field khác sau này).
- `data/processed/reviews.csv` — bảng gộp sạch, chỉ giữ cột cần dùng:

| Cột | Ý nghĩa |
|---|---|
| `app` | tên app (zalo/telegram/whatsapp/viber) |
| `role` | treatment / control / control_beneficiary |
| `review_id` | mã review, dùng để loại trùng nếu cần |
| `rating` | điểm 1-5 sao |
| `review_date` | ngày đăng review |
| `review_text` | nội dung review (dùng cho Phase 3 phần sentiment) |
| `thumbs_up` | số người bấm "hữu ích" cho review đó |
| `is_post_event` | `True` nếu review đăng từ 26/12/2025 trở đi — cột này chính là biến "Post" trong công thức diff-in-differences ở Phase 3 |
