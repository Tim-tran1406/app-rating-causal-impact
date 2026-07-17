# Phase 3 — Difference-in-Differences (mô hình định lượng)

## Nhắc lại ý tưởng (đã giải thích khi lên kế hoạch)

Không thể chỉ nhìn "Zalo giảm 2.0 điểm" và kết luận đó là tác động của ToS
mới — vì Telegram (không liên quan gì đến Zalo) cũng giảm 0.52 điểm cùng
giai đoạn. Phải trừ phần "giảm nền" đó ra:

```
Tác động THẬT = (Zalo sau − Zalo trước) − (Control sau − Control trước)
              = (1.149 − 3.146) − (2.629 − 3.147)
              = (−1.997)        − (−0.518)
              = −1.479 sao
```

Con số `-1.479` chính là "diff-in-differences" — hiệu của 2 hiệu. Script
`03_diff_in_diff.py` tính đúng con số này (ra `-1.478`, lệch nhỏ do làm
tròn) nhưng bằng hồi quy (regression) thay vì tính tay, để có thêm
**khoảng tin cậy** và **p-value** đi kèm.

## Mô hình hồi quy dùng để tính

```
rating = b0 + b1·is_treatment + b2·is_post + b3·(is_treatment × is_post) + sai số
```

- `is_treatment` = 1 nếu là review của Zalo, 0 nếu là app đối chứng.
- `is_post` = 1 nếu review đăng từ 26/12/2025 trở đi.
- `is_treatment × is_post` (số hạng tương tác) — **đây chính là hệ số DiD**,
  trả lời đúng câu hỏi "Zalo thay đổi NHIỀU HƠN app đối chứng bao nhiêu,
  tính riêng phần do sự kiện gây ra."

Dùng "robust standard errors" (`cov_type="HC1"`) vì các nhóm có cỡ mẫu
chênh lệch cực lớn (Zalo sau sự kiện có 52,984 review, Viber trước sự
kiện chỉ có 91) — công thức sai số chuẩn thông thường giả định các nhóm
đồng đều, không phù hợp ở đây.

## Bước bắt buộc trước khi tin kết quả: kiểm tra "Parallel Trends"

Diff-in-diff chỉ đúng nếu Zalo và app đối chứng **vốn dĩ đã di chuyển
cùng xu hướng** trước khi sự kiện xảy ra — nếu chúng đã lệch nhau sẵn từ
trước, không thể đổ hết cho ToS mới được.

Script kiểm tra bằng cách: chỉ dùng dữ liệu **trước** sự kiện, xem rating
của Zalo có tăng/giảm nhanh hơn app đối chứng theo thời gian không (hồi
quy `rating ~ is_treatment × tuần`, chỉ trên dữ liệu pre-event). Nếu hệ số
tương tác không có ý nghĩa thống kê (p > 0.05), nghĩa là 2 đường đi song
song trước đó — điều kiện được thỏa.

**Kết quả cả 3 app đối chứng đều pass** (p = 0.515 / 0.193 / 0.901, đều >
0.05) — nghĩa là trước sự kiện, Zalo không có xu hướng lệch sẵn so với
Telegram/WhatsApp/Viber. Đây là điều kiện tiên quyết để tin vào bước
diff-in-diff tiếp theo.

## Kết quả chính

| Đối chứng | Ước lượng DiD | Khoảng tin cậy 95% | p-value | Ghi chú |
|---|---|---|---|---|
| **Telegram** | **−1.478 sao** | [−1.700, −1.257] | 4.45×10⁻³⁹ | Đáng tin cậy nhất — không hưởng lợi từ vụ Zalo |
| WhatsApp | −3.073 sao | [−3.300, −2.846] | 2.74×10⁻¹⁵⁵ | Phóng đại — vì WhatsApp tự tăng rating do "hưởng lợi" |
| Viber | −2.872 sao | [−3.294, −2.450] | 1.29×10⁻⁴⁰ | Tương tự WhatsApp |

**Vì sao dùng Telegram làm con số chính, không lấy trung bình 3 cái?**
Nếu gộp cả WhatsApp/Viber vào tính trung bình, phần rating TĂNG của chúng
(do hưởng lợi từ chính sự kiện đang phân tích) sẽ vô tình bị tính là
"đường nền không đổi" — làm con số tác động bị thổi phồng. Về mặt phương
pháp luận, chỉ có Telegram thỏa điều kiện "không bị ảnh hưởng bởi chính
sự kiện" — nên là đối chứng hợp lệ duy nhất cho con số kết luận cuối
cùng. WhatsApp/Viber vẫn hữu ích, nhưng để **kể câu chuyện phụ** ("người
dùng bỏ đi đâu"), không dùng để tính con số chính.

**Ý nghĩa con số:** p = 4.45×10⁻³⁹ nhỏ tới mức gần như không thể là do
ngẫu nhiên (để so sánh, ngưỡng thường dùng là p < 0.05). Với gần 60,000
review làm nền, kết luận **ToS mới của Zalo làm giảm khoảng 1.48 sao đánh
giá trung bình, một cách chắc chắn về mặt thống kê** — không phải hiệu
ứng mùa vụ hay trùng hợp.
