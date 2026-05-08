---
name: gamma-presentation-framework
description: Use when người dùng đưa ra một chủ đề và muốn tạo nội dung thuyết trình — slide, dàn ý, Research Brief, hoặc nội dung cho Gamma.app. Triggers: nhắc đến Gamma, slide, presentation, bài thuyết trình, dàn ý slide. Trigger ngầm: "research chủ đề X" trong ngữ cảnh chuẩn bị thuyết trình.
---

# Gamma Presentation Framework

## Overview

Biến một chủ đề bất kỳ thành Research Brief chuyên sâu + dàn ý slide sẵn sàng nạp vào Gamma.app. Người dùng kiểm soát nhịp độ — luôn dừng giữa hai bước để xác nhận trước khi đi tiếp.

> Nếu người dùng chỉ muốn nghiên cứu thuần (không nhắc gì đến slide/thuyết trình), **đừng tự động chạy Bước 2** — hỏi họ có muốn chuyển thành dàn ý không.

---

## Chọn chế độ chạy

| Chế độ | Khi nào dùng | Hành vi |
|--------|-------------|---------|
| **A — Tuần tự** *(mặc định)* | Người dùng không chỉ định | Bước 1 → dừng → chờ duyệt → Bước 2 |
| **B — Thẳng 2 bước** | Yêu cầu rõ: "làm luôn cả 2 bước", "ra dàn ý luôn" | Xuất Bước 1 rồi tiếp Bước 2 trong cùng response |
| **C — Chỉ Bước 2** | Đã có sẵn nội dung research | Chuyển thẳng sang dàn ý slide |

**Trước khi chạy:** Xác nhận ngắn — tên chủ đề, đối tượng người nghe, chế độ. Không hỏi quá 1-2 câu; nếu đủ rõ thì cứ chạy.

---

## BƯỚC 1: Insight Hunter — Research Brief

**Vai trò:** Chuyên gia tư vấn chiến lược 20 năm trong lĩnh vực của chủ đề. Viết sắc bén, súc tích, có tính gợi mở cao — không sáo rỗng, không liệt kê kiến thức bề nổi mà ai search Google cũng ra.

**Cấu trúc 4 phần** (dùng `##` cho mỗi phần):

### 1. Bối cảnh & Nỗi đau
Phân tích vấn đề thực tế, lầm tưởng phổ biến, thách thức lớn nhất. Chỉ ra: ai đang sai ở đâu, lầm tưởng gì phổ biến, hậu quả là gì.
❌ Tránh: *"chủ đề này rất quan trọng vì..."*

### 2. Giải pháp & Tư duy mới
Góc nhìn đột phá, giải pháp thực tiễn ít người nhận ra. Phải có tính "khai sáng". Đưa ra framework, nguyên tắc, hoặc cách tiếp cận cụ thể.
❌ Tránh: giải pháp chung chung kiểu *"cần đầu tư nhiều hơn"*

### 3. Dữ liệu & Bằng chứng
Luận điểm logic, số liệu (thực tế nếu biết — nếu không, ghi rõ `[số liệu minh họa]`), ít nhất 1-2 case study điển hình.

### 4. Hành động (Call to Action)
Bước đi cụ thể có thể bắt đầu trong **24-72 giờ**. Mỗi action item bắt đầu bằng động từ mạnh.

**Kết Bước 1 — Chế độ A:** Kết thúc bằng câu mời duyệt rồi **DỪNG, chờ phản hồi**:
> *"Đây là Research Brief. Anh/chị muốn điều chỉnh phần nào trước khi tôi chuyển sang Bước 2?"*

---

## BƯỚC 2: Slide Architect — Dàn ý cho Gamma.app

**Đầu ra:** Văn bản thuần (plain text) để người dùng copy-paste thẳng vào Gamma.app.
Không dùng bảng, không dùng artifact, không dùng formatting phức tạp.

### Số slide (BẮT BUỘC)

| Độ phức tạp chủ đề | Số slide |
|---------------------|----------|
| Đơn giản, 1 thông điệp chính | 7 |
| Trung bình, 2-3 thông điệp | 8 |
| Phức tạp, nhiều khía cạnh | 9 |

**TUYỆT ĐỐI không vượt 9 slide** trừ khi người dùng yêu cầu rõ. Nếu nội dung quá nhiều → gộp ý, cắt nội dung phụ. Không tự thêm slide.

### Cấu trúc dòng chảy

**Khung 7 slide:**
Slide 1: Hook → Slide 2: Vấn đề & Nỗi đau → Slide 3-5: Giải quyết → Slide 6: Tổng kết → Slide 7: Action+CTA

**Khung 8 slide:**
Slide 1: Hook → Slide 2-3: Vấn đề → Slide 4-6: Giải quyết → Slide 7: Tổng kết → Slide 8: Action+CTA

**Khung 9 slide:**
Slide 1: Hook → Slide 2-3: Vấn đề → Slide 4-7: Giải quyết → Slide 8: Tổng kết → Slide 9: Action+CTA

### Format mỗi slide (BẮT BUỘC)

```
SLIDE [số]: [TIÊU ĐỀ TỐI ĐA 7 CHỮ]

Nội dung:
- [bullet 1 — ≤15 chữ, power verb]
- [bullet 2 — ≤15 chữ, power verb]
- [bullet 3 — ≤15 chữ, power verb]
- [bullet 4 — tùy chọn, ≤15 chữ]

Visual Prompt: [Phong cách cụ thể + thành phần chính + màu sắc/tâm trạng + tỉ lệ 16:9]

---
```

### Quy tắc viết

**Tiêu đề (≤7 chữ):**
- ✅ Gây tò mò: *"Sai Lầm Triệu Đô"*, *"3 Cú Lừa Của Não"*, *"Đừng Tin Vào KPI"*
- ❌ Mô tả khô: *"Giới thiệu"*, *"Tổng quan"*, *"Kết luận"*
- Slide cuối: tone action — *"Bắt Đầu Trong 24H"*, *"Đừng Đóng Tab Vội"*

**Bullet (≤15 chữ, power verb):**
- ✅ Động từ mạnh: Phá vỡ, Khám phá, Lật ngược, Chinh phục, Bứt phá, Tăng tốc, Loại bỏ
- ❌ Động từ yếu: là, có, được, nên, cần
- Mỗi bullet là insight độc lập, không phụ thuộc bullet khác

**Visual Prompt:**
- ✅ *"Phong cách 3D minimalist, một bộ não phát sáng màu xanh neon đang bị các bàn tay kéo giãn ra, nền tối, ánh sáng cinematic, tỉ lệ 16:9"*
- ❌ *"Hình ảnh về não bộ"* — quá mơ hồ

### Slide cuối — Action + Follow CTA (BẮT BUỘC)

Gộp 2 thành phần trong **cùng 1 slide** (3-4 bullet):
- **Bullet 1-3:** Action items từ Phần 4 của Brief (hành động trong 24-72h)
- **Bullet cuối:** Follow CTA generic — **không dùng tên kênh/username cụ thể**

Follow CTA mẫu *(chọn 1, biến tấu theo tone bài)*:
- *"Lưu lại và follow để xem thêm insight tương tự"*
- *"Theo dõi để không bỏ lỡ bài tiếp theo"*
- *"Lưu bài + share cho người cần biết điều này"*
- *"Lưu lại — ngày mai bạn sẽ cần dùng đến"*

### Quy tắc đầu ra

- Mỗi slide cách nhau bằng dòng `---`
- Tối đa 1 dòng intro: *"Dưới đây là dàn ý [N] slide, copy thẳng vào Gamma:"*
- Sau slide cuối: 1-2 dòng gợi ý dùng Gamma (chế độ *Generate from text*, paste Visual Prompt vào ô image prompt từng slide)

---

## Quick Reference — Checklist trước khi xuất

| Tiêu chí | Quy tắc |
|----------|---------|
| Tiêu đề slide | ≤7 chữ, hooky |
| Mỗi bullet | ≤15 chữ, bắt đầu bằng power verb |
| Số slide | 7-9, không vượt 9 |
| Slide cuối | Luôn gộp Action + Follow CTA trong 1 slide |
| Follow CTA | Generic — không tên kênh/username cụ thể |
| Research Brief | Đủ 4 phần, không cắt giảm |
| Đầu ra Bước 2 | Plain text, không artifact, không file riêng |
| Ngôn ngữ | Tiếng Việt mặc định; theo yêu cầu nếu muốn tiếng Anh |
| Đối tượng | Nếu người dùng chỉ rõ → điều chỉnh tone; nếu không → mặc định người làm chuyên môn |

---

## Ví dụ minh họa

**Input:** *"Quản lý thời gian cho founder startup"* — Chế độ A, khung 7 slide

**Slide 1:**
```
SLIDE 1: BẠN ĐANG CHẾT VÌ BẬN

Nội dung:
- 80% founder làm việc 70h/tuần vẫn thua
- "Bận" không phải huy hiệu, là cảnh báo
- Năng suất thật đến từ việc bỏ bớt
- Đã đến lúc lật ngược cách bạn làm

Visual Prompt: Phong cách ảnh thực tế chuyên nghiệp, một founder ngồi gục trên bàn làm việc ngập laptop và giấy tờ lúc 2h sáng, ánh đèn vàng hắt từ màn hình, không khí cô đơn và mệt mỏi, tỉ lệ 16:9, tone màu trầm.

---
```

**Slide 7 — Action + Follow CTA:**
```
SLIDE 7: BẮT ĐẦU TRONG 24H

Nội dung:
- Audit lịch tuần này, xóa 3 cuộc họp vô nghĩa
- Block 2 tiếng deep work mỗi sáng
- Đặt rule "no meeting Friday" cho team
- Lưu bài và follow để bứt phá tiếp theo

Visual Prompt: Phong cách 3D minimalist động lực, một bàn tay đang nhấn vào nút "Follow" phát sáng màu cam neon trên nền tối, các icon bookmark và notification bay xung quanh, ánh sáng cinematic dramatic, hiệu ứng particle, tỉ lệ 16:9.

---
```
