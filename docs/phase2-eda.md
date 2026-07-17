# Phase 2 — Exploratory Data Analysis (EDA)

## Vì sao phải nhìn biểu đồ trước khi chạy thống kê?

Vì thống kê có thể "nói dối gọn gàng" nếu dữ liệu có vấn đề mà bạn không
biết (outlier, thiếu dữ liệu 1 đoạn, xu hướng phi tuyến...). Nhìn biểu đồ
trước giúp phát hiện sớm — nếu hình dáng dữ liệu vô lý, không cần chạy mô
hình phức tạp làm gì.

## `scripts/02_eda.py` làm gì

1. Đọc `data/processed/reviews.csv` (59,839 review từ Phase 1).
2. Gom review theo **tuần** thay vì theo ngày — dữ liệu theo ngày quá nhiễu
   (1 app ít review có ngày 0 review, ngày 5 review, rating trung bình
   nhảy loạn xạ). Theo tuần mượt hơn, vẫn đủ chi tiết để thấy xu hướng.
3. Vẽ 2 biểu đồ, lưu vào `docs/figures/`.

## Kết quả — 2 phát hiện chính

### 1. `weekly_rating_trend.png` — Zalo rơi thẳng đứng đúng mốc sự kiện

Trước 26/12/2025, cả 4 app dao động cùng vùng 2.7–3.9 sao (nhiễu bình
thường, không ai có xu hướng rõ rệt hơn ai). **Ngay tuần sự kiện xảy ra,
Zalo rơi từ ~3.2 xuống dưới 1.2 sao** — không app nào khác có cú rơi
tương tự. Zalo hồi phục dần trong 2 tháng sau nhưng vẫn ở mức 2.5–2.8,
**thấp hơn hẳn mức 3.0–3.4 trước đó**. WhatsApp và Viber thì ngược lại,
**tăng lên** sau mốc này — khớp với giả thuyết "hưởng lợi từ làn sóng rời
Zalo" đã nêu ở Phase 0.

### 2. `weekly_review_volume.png` — làn sóng review đổ về Zalo

Trục tung dùng thang **log** vì chênh lệch quá lớn để vẽ thang thường.
Zalo thường có ~400-500 review/tuần, nhưng **tuần sự kiện nhảy vọt lên
~40,000 review/tuần** (gấp ~80 lần bình thường) rồi giảm dần về mức cũ sau
2 tháng — đúng kiểu "review bombing" khi người dùng giận dữ đồng loạt vào
chấm 1 sao. Đây là bằng chứng độc lập (không phải rating) cho thấy đây là
phản ứng thật, quy mô lớn — không phải nhiễu ngẫu nhiên.

## Bảng số trước/sau (in ra từ script)

| App | Trước (n) | Rating TB trước | Sau (n) | Rating TB sau |
|---|---|---|---|---|
| Zalo | 3,938 | 3.146 | 52,984 | **1.149** |
| Telegram | 502 | 3.147 | 755 | 2.629 |
| WhatsApp | 376 | 3.157 | 751 | 4.233 |
| Viber | 91 | 2.923 | 442 | 3.799 |

Zalo giảm 2.0 điểm tuyệt đối — nhưng Telegram cũng giảm nhẹ (0.52 điểm),
còn WhatsApp/Viber lại **tăng**. Đây chính là lý do phải dùng
diff-in-differences (Phase 3) thay vì chỉ so "trước/sau" của riêng Zalo:
phải trừ đi phần biến động mà ngay cả app không liên quan cũng có, mới ra
đúng phần do ToS mới gây ra.
