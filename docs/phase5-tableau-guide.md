# Phase 5 — Hướng dẫn dựng Dashboard Tableau (bạn tự làm phần này)

Đây là phần của bạn — dưới đây là 3 file dữ liệu đã chuẩn bị sẵn và gợi ý
cách kéo thả, không cần chỉnh sửa dữ liệu thêm nữa.

## 3 file dữ liệu, kết nối trực tiếp vào Tableau (File → CSV, không cần Postgres)

### 1. `data/processed/weekly_ratings.csv` — dùng cho biểu đồ xu hướng chính
Cột: `app`, `review_date` (mốc cuối mỗi tuần), `avg_rating`, `n_reviews`.

**Gợi ý chart:** kéo `review_date` vào Columns, `avg_rating` vào Rows, `app`
vào Color → ra line chart 4 màu giống hệt biểu đồ `docs/figures/weekly_rating_trend.png`
đã xem. Thêm 1 **Reference Line** cố định tại ngày 26/12/2025 (chuột phải
trục → Add Reference Line) để đánh dấu mốc sự kiện.

### 2. `data/processed/tableau_reviews.csv` — dùng cho breakdown chủ đề + KPI
Cột quan trọng: `app`, `rating`, `review_date`, `is_post_event` (true/false),
`days_since_event` (số ngày cách sự kiện, âm là trước), `complaint_theme`
(chỉ có giá trị với review ≤2 sao).

**Gợi ý chart:**
- Bar chart: filter `app = zalo` và `is_post_event = true`, kéo
  `complaint_theme` vào Rows, đếm số dòng (Count) vào Columns → ra đúng
  bảng breakdown đã thấy trong `docs/phase4-business-interpretation.md`.
- Filter tương tác: đặt `app` làm Filter hiện trên dashboard, để khi bấm
  chọn app khác thì các chart khác tự lọc theo (Dashboard → Use as Filter).

### 3. `data/processed/did_results.csv` — dùng cho thẻ KPI
Cột: `control_app`, `n_obs`, `did_estimate`, `ci_low`, `ci_high`, `p_value`.

**Gợi ý chart:** dùng dòng `control_app = telegram` (con số đáng tin cậy
nhất, xem lý do trong `phase3-diff-in-diff.md`) làm 1 thẻ Text/KPI đơn
giản, viết tay nội dung kiểu: *"Tác động ước tính: −1.48 sao [KTC 95%:
−1.70, −1.26], p < 0.001"* — Tableau không tự tính khoảng tin cậy, nên
thẻ này chỉ cần hiển thị con số đã có sẵn từ Phase 3, không cần tính lại.

## Cấu trúc dashboard gợi ý (từ kế hoạch đã thống nhất ban đầu)

1. **Trên cùng:** thẻ KPI (điểm ②) — con số tác động, để người xem thấy
   ngay kết luận.
2. **Giữa:** line chart xu hướng rating 4 app (điểm ①) — bằng chứng trực
   quan.
3. **Dưới:** bar chart breakdown chủ đề complaint (điểm ②) — giải thích
   "vì sao".
4. Thêm 1 text box nhỏ ghi giới hạn phân tích (copy từ phần "Giới hạn"
   trong `phase4-business-interpretation.md`) — cho thấy bạn hiểu rõ
   phân tích của mình, không chỉ khoe con số đẹp.

## Khi xong

Publish lên **Tableau Public** (File → Save to Tableau Public), lấy link,
gắn vào README của repo này.
