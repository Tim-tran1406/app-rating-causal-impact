# Phase 4 — Diễn giải kinh doanh & Giới hạn phân tích

## Kết luận, viết theo ngôn ngữ báo cáo (không phải ngôn ngữ thống kê)

> Việc Zalo áp đặt điều khoản dịch vụ mới (chia sẻ dữ liệu cá nhân bắt
> buộc, "đồng ý tất cả hoặc bị xóa tài khoản") vào 26/12/2025 đã làm
> **giảm khoảng 1.48 sao** trên thang đánh giá 5 sao của Google Play, một
> cách chắc chắn về mặt thống kê (không phải do trùng hợp mùa vụ hay biến
> động thị trường chung — đã kiểm chứng bằng nhóm đối chứng Telegram).
> Mức giảm này duy trì suốt hơn 2 tháng sau sự kiện, không phải cú sốc
> tạm thời rồi quay lại bình thường ngay.

## Bằng chứng "tại sao" — trích trực tiếp từ review thật

Không chỉ con số, đọc thẳng nội dung review (những review nhiều lượt
"hữu ích" nhất) cho thấy đúng nguyên nhân là điều khoản mới, không phải
lỗi kỹ thuật ngẫu nhiên:

> "bắt kiểm soát thông tin cá nhân, ai dám dùng nữa" — 2,733 lượt hữu ích
>
> "Quá tệ! ép người quá đáng! không thể chấp nhận được! ... đã dùng từ
> năm 2012" — 3,278 lượt hữu ích
>
> "xài cũng lâu rồi, mà nay bắt đồng ý với điều kiện đồng ý chia sẻ thông
> tin là tui thấy ớn rồi" — 1,540 lượt hữu ích

Một chủ đề phàn nàn khác cũng xuất hiện nhiều: mất phí tạo tài khoản/đặt
lại mật khẩu (ví dụ "giờ tạo zalo tốn 5k, quên mật khẩu thì 1k") — đây có
thể là 1 thay đổi chính sách khác diễn ra cùng thời điểm, hoặc là hiểu
lầm lan truyền trong làn sóng giận dữ chung. Không thể tách bạch 100%
phần này khỏi tác động của ToS chỉ bằng dữ liệu rating — nêu rõ ở phần
giới hạn bên dưới.

## Bằng chứng phụ: KHỐI LƯỢNG review, không chỉ điểm số

Zalo thường nhận ~400-500 review/tuần. Tuần xảy ra sự kiện, con số này
**nhảy vọt lên ~40,000/tuần** (gấp ~80 lần) — một tín hiệu độc lập,
không phụ thuộc vào cách tính rating, cho thấy đây là phản ứng tập thể
quy mô lớn, không phải nhiễu thống kê hay một nhóm nhỏ bất mãn.

## Phân loại chủ đề complaint (rule-based, xem `scripts/04_prepare_tableau_export.py`)

Gắn nhãn chủ đề cho các review ≤2 sao của Zalo sau sự kiện bằng cách dò từ
khóa (minh bạch, dễ giải thích — không dùng model học máy để giữ tính
diễn giải được):

| Chủ đề | Tỷ lệ |
|---|---|
| Khác / chung chung (than vãn ngắn, không nêu lý do cụ thể) | 79.5% |
| Ép buộc đồng ý / mất lựa chọn | 13.1% |
| Quyền riêng tư / chia sẻ dữ liệu | 4.8% |
| Phí / mất tiền | 1.8% |
| Lỗi kỹ thuật (OTP/đăng nhập/crash) | 0.8% |

**Nói thật:** phần lớn (79.5%) chỉ là câu than ngắn kiểu "tệ", "quá tệ",
"lừa đảo" — đúng bản chất của 1 làn sóng review giận dữ (review bombing),
không phải ai cũng viết lý do chi tiết. Cách dò từ khóa đơn giản còn bỏ
sót các biến thể chính tả không dấu/viết tắt (ví dụ "bắt buột" thay vì
"bắt buộc"), nên tỷ lệ 13.1%/4.8% ở trên là **cận dưới** (số thật có thể
cao hơn). Dù vậy, trong nhóm ~20% có nêu lý do rõ ràng, "bị ép buộc/mất
lựa chọn" đứng đầu — khớp đúng với nội dung sự kiện đang phân tích, không
phải suy diễn.

## Giới hạn của phân tích (phải nói rõ khi trình bày)

1. **Review trên Google Play là mẫu tự chọn (self-selected)** — người
   giận dữ có xu hướng để lại review nhiều hơn người hài lòng bình
   thường. Con số "-1.48 sao" phản ánh đúng sự thay đổi trong **những
   người chọn để lại đánh giá**, không chắc đại diện cho toàn bộ người
   dùng Zalo nói chung.
2. **Rating ≠ rời bỏ ứng dụng thật (churn)** — người review 1 sao vẫn có
   thể tiếp tục dùng Zalo hàng ngày (vì không có lựa chọn thay thế đủ
   tốt ở VN). Phân tích này đo **danh tiếng/thiện cảm bị tổn hại**, chưa
   đo được tác động lên doanh thu hay số người dùng thực rời đi.
3. **Không tách bạch được 100% nguyên nhân** — làn sóng review có lẫn cả
   phàn nàn không liên quan trực tiếp ToS (ví dụ phí tạo tài khoản), nên
   con số -1.48 sao là tác động của "cả đợt khủng hoảng nói chung quanh
   Zalo giai đoạn này", có thể hơi rộng hơn phạm vi thuần túy của riêng
   điều khoản ToS.
4. **Giả định "parallel trends" chỉ kiểm chứng được trong quá khứ gần**
   (2 tháng trước sự kiện) — không đảm bảo đúng mãi mãi, chỉ là bằng
   chứng hợp lý nhất có được với dữ liệu công khai.

## Khuyến nghị (giọng BA — nếu đây là báo cáo nộp cho lãnh đạo)

- Cơ chế "đồng ý tất cả hoặc bị xóa tài khoản" (all-or-nothing consent)
  có chi phí danh tiếng đo lường được rất lớn (~1.5 sao, kéo dài hàng
  tháng) — nên cân nhắc cơ chế cho phép người dùng chọn từng mục dữ liệu
  muốn chia sẻ, thay vì ép chọn 1 trong 2.
- Chi phí này không chỉ là cảm tính — thực tế đã kèm theo hậu quả pháp lý
  (VNG bị phạt ~31,000 USD) — cho thấy rủi ro danh tiếng và rủi ro pháp
  lý thường đi cùng nhau trong các thay đổi chính sách dữ liệu.
- Nếu buộc phải thay đổi điều khoản tương tự trong tương lai, nên có lộ
  trình truyền thông rõ ràng trước, thay vì áp dụng đột ngột — dữ liệu
  cho thấy đây là 1 sự kiện "sốc" (rating rơi ngay lập tức trong tuần đầu),
  không phải suy giảm từ từ.
