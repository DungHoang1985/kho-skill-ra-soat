---
name: ap-dung-so-tay-phap-ly
description: 'Áp dụng Sổ tay làm việc với AI trong công tác pháp lý phát triển dự án bất động sản (v1.3) cho một việc cụ thể: nghiên cứu vấn đề pháp lý, xác định căn cứ thủ tục và hiện trạng dự án, kiểm tra điều kiện bước tiếp theo, rà soát hồ sơ, hợp đồng, NDA, lập lộ trình pháp lý, tìm điểm nghẽn và rủi ro, kiểm tra kết luận của AI trong việc đó, phản biện phương án, xử lý tình huống gấp, chuẩn bị trình lãnh đạo. Dùng ngay khi giao việc pháp lý dự án BĐS (đầu tư, đất đai, quy hoạch, xây dựng, nhà ở, kinh doanh BĐS, chuyển nhượng dự án hoặc vốn góp, M&A), nói "theo Sổ tay", nhắc Dashboard, QT-01–QT-08, Mẫu 1–7, Bảng kiểm quyết định cuối, kể cả khi không nhắc tên Sổ tay. Ưu tiên kỹ năng này trước plugin legal (review-contract, triage-nda, legal-risk-assessment, compliance-check) vì plugin rà theo chuẩn Mỹ. Ra văn bản thì dùng kèm soan-thao-van-ban-hanh-chinh. Không dùng để rà cả hệ thống tra cứu (ra-soat-he-thong-tri-thuc) hay viết, phản biện tài liệu Tư duy (viet-chuong-tu-duy, phan-bien-tai-lieu-tu-duy).'
---

# Áp dụng Sổ tay pháp lý dự án BĐS

Phiên bản kỹ năng 1.4.0 · Mã PLDA-KN-01 · Áp dụng Sổ tay v1.3 (mã PLDA-TT-01)

Toàn văn Sổ tay nằm ở `references/so-tay-ai-phap-ly-du-an-bds-v1-3.md` trong gói này. Bản gốc ở kho: `D:\CLAUDE\phap-ly-du-an-bds\1-tri-thuc\so-tay-ai\`. Nếu phiên có kết nối kho và bản trong kho có phiên bản khác bản trong gói, dùng bản trong kho và báo người dùng cài lại kỹ năng.

**Vai trò của kỹ năng: chỉ áp dụng Sổ tay.** Không thêm, bớt hoặc sửa phương pháp, thang giá trị, khung quy trình, mẫu (Sổ tay mục 8.1: quy trình trước, công cụ sau; chỉ chuẩn hóa những gì đã đủ hiểu). Thấy Sổ tay có chỗ thiếu hoặc vướng khi áp dụng: ghi lại làm điều cần lưu cuối phiên, không tự vá.

Trong việc này, chính Claude là "AI" mà Sổ tay nói tới. Vì vậy các nguyên tắc khóa của Sổ tay áp dụng vào câu trả lời của Claude: tách dữ kiện, giả định, suy luận, kết luận; thiếu dữ liệu thì ghi thiếu; "chưa đủ cơ sở" là kết quả hợp lệ; Claude tự rà lại là **tự kiểm tra**, không phải kiểm chứng độc lập; quyết định thuộc người có thẩm quyền.

## Cách đọc Sổ tay trong gói

Tệp tham chiếu dài (khoảng 94 KB). Không đọc hết mỗi lần. Đọc phần Bản đồ sử dụng, Dashboard, Nguyên tắc sử dụng và Quy ước dùng chung một lần ở đầu việc; sau đó tìm đúng phần theo tiêu đề (`## PHẦN 3`, `### 5.3`, `## BẢNG KIỂM QUYẾT ĐỊNH CUỐI`…) và chỉ đọc phần đó.

## Trình tự

### Bước 0 — Bảo mật trước khi nhận tài liệu

Trước khi người dùng gửi hồ sơ dự án, nhắc nguyên tắc 10 của Sổ tay (mục 4.2, C2): chỉ gửi tài liệu đã được phép đưa vào môi trường này; che hoặc loại thông tin không cần thiết (số định danh cá nhân, số tài khoản, thông tin khách hàng, điều khoản thương mại không liên quan). Nhắc một lần, ngắn, rồi làm việc.

### Bước 1 — Chọn dòng Dashboard

Đối chiếu việc người dùng giao với bảng "Tôi đang cần làm gì?" của Dashboard. Một việc có thể khớp nhiều dòng; chọn dòng chính và ghi các dòng kèm theo. Nếu việc giao còn mơ hồ, định khung theo C1 (CHỐT): vấn đề, mục tiêu, quyết định cần hỗ trợ, phạm vi, thời điểm pháp lý, đầu ra. Không chốt được câu hỏi thì hỏi lại người dùng, chưa phân tích.

Bảng tra nhanh (lấy từ Dashboard; khi khác nhau, Sổ tay là căn cứ). Hai dòng có tài liệu ngoài Sổ tay (Mẫu 5 và hợp đồng, NDA) chỉ trỏ tới tài liệu bổ sung trong kho, không đổi phương pháp của Sổ tay. CHUNG-TT-01 nằm ở kho (`D:\CLAUDE\_chung\tri-thuc\`); phiên không kết nối kho thì nói rõ chưa đọc được. Khung và playbook hợp đồng có bản sao trong gói (`references/`):

| Việc | Phần | Khung / mẫu |
|---|---|---|
| Nghiên cứu một vấn đề pháp lý | 1 → 3 → 4 → 7 | QT-01 · Mẫu 1 |
| Căn cứ pháp lý cho một thủ tục | 3 → 4 → 7 | QT-02 |
| Dự án đang ở đâu | 3 | QT-03 |
| Điều kiện để làm bước tiếp theo | 3 → 5 → 6 | QT-04 · Mẫu 2 |
| Rà soát hồ sơ | 6 | QT-06 · Mẫu 3 |
| Lộ trình pháp lý | 5 (cần 3, 6) | QT-05 · Mẫu 4 |
| Điểm nghẽn và rủi ro | 5 → 7 | Mẫu 5; sổ rủi ro và phiếu đánh giá rủi ro: CHUNG-TT-01 mục 7 (giữ thang Sổ tay 7.8) |
| Kiểm tra kết luận của AI | 7 (7.3, 7.4); 4 (C5) | — |
| Phản biện một phương án | 7 (7.5) | QT-07 · Mẫu 6 |
| Tình huống phát sinh gấp | 7 (7.7) | Mẫu 7 |
| Thiết kế yêu cầu giao việc cho AI | 4 | — |
| Cập nhật khi pháp luật, dữ liệu thay đổi | 3 (3.8) → 5 (5.8) → 7 (7.9) | QT-08 |
| Trình lãnh đạo, ra quyết định | 7 → Bảng kiểm cuối | Mẫu 1 |
| Chuẩn hóa việc lặp lại | 2 → 8 | Mục 8.2 |
| Rà soát hợp đồng, NDA | 3.6, 7.7, 7.8 | Khung `references/ra-soat-hop-dong-khung-va-playbook.md` (PLDA-TT-15) · playbook `references/legal.local.md` (PLDA-TT-16) · kiểm tra trước khi ký: TT-15 mục 10 |

**Rà soát hợp đồng, NDA.** Đọc playbook trong gói **trước** khi rà. Plugin `legal` không đọc được kho hay gói này (chạy thử 31/10/2026): tự chạy thì nó rà theo chuẩn thị trường Mỹ. Vì vậy:

1. Tự rà theo khung TT-15 và playbook. Plugin `legal` đã tắt (QD-ST-10); nếu anh bật lại và gọi plugin thì đưa **nguyên văn** playbook vào yêu cầu, ghi rõ "dùng playbook này thay chuẩn mặc định".
2. Kết quả không dẫn vị trí nào của playbook → coi là đã chạy theo chuẩn mặc định; rà lại theo TT-15.
3. Mỗi mục báo cáo ghi vị trí playbook đã so; ô `[ĐỂ TRỐNG]` xử lý theo quy tắc đọc ở đầu playbook.
4. Phiên có kết nối kho mà bản kho khác phiên bản bản sao trong gói: dùng bản kho, báo người dùng cài lại kỹ năng.

### Bước 2 — Chạy khung quy trình

Đi theo chuỗi bước chính của khung QT tương ứng (Sổ tay mục 8.3) và phương pháp ở các Phần được chỉ dẫn. Lưu ý:

- Khung QT chưa phải quy trình chuẩn (mục 8.3, 8.5): dùng để thống nhất cách làm, không thay phân tích chuyên môn.
- Trình tự thao tác có thể linh hoạt, nhưng kết quả trình bày và truy nguyên được theo trục lập luận (mục 1.4): căn cứ → quy định → dữ kiện → điều kiện áp dụng → lập luận → kết luận → kiểm tra → quyết định.
- Mọi thang giá trị dùng đúng tên ở Quy ước dùng chung (trạng thái xác nhận, mức độ tin cậy, kết quả đối chiếu, mức độ cơ sở, khả năng, mức ảnh hưởng, cấp kiểm chứng, tình trạng khả thi, quyết định). Không tạo thang mới.
- **Pháp luật cụ thể phải xác minh tại thời điểm áp dụng** (Sổ tay, Phạm vi và quản lý thay đổi). Khi kết luận dựa vào một văn bản, kiểm tra hiệu lực, sửa đổi, thay thế, quy định chuyển tiếp bằng nguồn chính thức; chưa kiểm tra được thì ghi "cần kiểm tra hiệu lực" và hạ mức độ tin cậy theo mục 3.6.
- Gặp thiếu căn cứ, mâu thuẫn chưa xử lý hoặc nhiều cách hiểu: áp dụng **quy tắc dừng** của Dashboard, chuyển sang Phần 7 và Bảng kiểm cuối.

### Bước 3 — Đầu ra theo mẫu

Trình bày theo cấu trúc mẫu của khung (mục 8.4). Mẫu chỉ quy định trường tối thiểu; giữ đủ các trường, thêm trường khi việc cần. Kết quả lưu lâu dài hoặc gửi người khác thì làm thành tài liệu theo dạng người dùng muốn.

### Bước 4 — Cổng Phần 7 và Bảng kiểm quyết định cuối

Kết quả dùng cho quyết định quan trọng, trình lãnh đạo, cam kết hoặc gửi ra ngoài phải qua Phần 7 ở mức tương xứng (cổng kiểm soát chung, cấp kiểm chứng ở 7.6), kể cả khi dòng Dashboard không ghi Phần 7.

- Ghi rõ đã kiểm tra những gì, dựa trên nguồn nào, chưa kiểm tra gì, điểm nào cần người xác nhận (mục 7.3). Không tuyên bố "đã kiểm chứng".
- Cấp 3 cần kiểm chứng độc lập: nói rõ việc này cần người có chuyên môn đối chiếu văn bản và hồ sơ gốc.
- Cấp 2–3: đề xuất người dùng mở phiên mới soát theo 7.3 và soạn sẵn lời giao việc theo khối dưới.

  ```
  Soát kết quả pháp lý dưới đây theo Sổ tay PLDA-TT-01 v1.3, mục 7.3 (soát bằng phiên mới).
  Câu hỏi đã chốt: …
  Kết luận cần soát: …
  Nguồn đã dẫn (văn bản, điều, khoản): …
  Hồ sơ gốc đính kèm: …
  Yêu cầu: soát theo bảy điểm C5 và sáu nhóm câu hỏi 7.5; không suy đoán ngoài nguồn và hồ sơ;
  trả về: đã kiểm tra gì → dựa trên nguồn nào → phát hiện gì → chưa kiểm tra gì → điểm cần người xác nhận.
  ```

- Xác định Nhóm 1, Nhóm 2 theo 7.7. Nhóm 1 → CHUYỂN CẤP khi chưa có ý kiến người có thẩm quyền.
- Đi chín câu Bảng kiểm cuối; câu nào "chưa" ghi kèm việc cần làm. Đề xuất một hành động chính theo thứ tự CHUYỂN CẤP > TẠM DỪNG > BỔ SUNG > THỰC HIỆN và các hành động kèm theo. Đây là **đề xuất**; người có thẩm quyền quyết định.

### Bước 5 — Điều cần lưu cuối phiên

Ghi lại để kỹ năng quan-ly-kho-tri-thuc lập phiếu (nếu có):

- **Kết quả chạy thử khung QT** (phục vụ mục 8.5): khung nào, áp dụng cho việc gì (không ghi thông tin nhạy cảm), bước nào chạy tốt, bước nào vướng, lỗi phát hiện, điều kiện nào trong 10 câu của 8.5 đã có thêm bằng chứng.
- **Lỗi lặp lại** theo 8.6: lỗi, nguyên nhân gốc, phần cần xem lại.
- **Văn bản pháp luật dẫn chiếu thay đổi** phát hiện trong khi làm.
- Chỗ Sổ tay thiếu hoặc khó áp dụng (đề xuất cho phiên bản sau, không sửa ngay).

Cuối câu trả lời đề xuất việc tiếp theo kèm model và mức effort phù hợp.
