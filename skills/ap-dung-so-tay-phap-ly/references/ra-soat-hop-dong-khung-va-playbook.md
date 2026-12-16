---
the_ho_so:
  ma: PLDA-TT-15
  ten: "Rà soát hợp đồng theo playbook — khung đánh giá, phân loại và đề xuất sửa"
  phien_ban: "1.1.0"
  trang_thai: "đã khóa"
  ban_goc: "Kho — D:\\CLAUDE\\phap-ly-du-an-bds\\1-tri-thuc\\hop-dong\\ra-soat-hop-dong-khung-va-playbook.md"
  cap_nhat: "2026-11-17"
  nguoi_duyet: "Dũng · PĐX-2026-023, PĐX-2026-028, PĐX-2026-056"
  van_ban_dan_chieu: []
  ghi_chu: "Chắt lọc từ plugin legal (review-contract, triage-nda, legal-response; signature-request từ PĐX-2026-056) của Anthropic, commit 2574e29. Không có căn cứ pháp lý Việt Nam nào được ghi sẵn: vị trí chuẩn của từng điều khoản nằm ở playbook PLDA-TT-16 và phải đối chiếu văn bản gốc khi áp dụng."
---

# RÀ SOÁT HỢP ĐỒNG THEO PLAYBOOK

## 1. Phạm vi và giới hạn

- Dùng cho hợp đồng, phụ lục, thỏa thuận bảo mật (NDA) mà công ty là một bên; bản tiếng Việt, tiếng Anh hoặc song ngữ.
- Đây là khung làm việc với AI, không phải tư vấn pháp lý. Kết quả rà soát là **đề xuất**; người có thẩm quyền quyết định ký, chấp nhận rủi ro hay đàm phán (Sổ tay 7.7, Nhóm 1).
- Mọi căn cứ pháp lý nêu trong một lần rà soát phải lấy từ thư viện `van-ban-phap-luat\` hoặc nguồn chính thức, kèm điều, khoản; không ghi từ trí nhớ.
- Kỹ năng `legal:review-contract` và `legal:triage-nda` (plugin đã cài) **không đọc được kho** (chạy thử 31/10/2026): tự chạy thì chúng rà theo "chuẩn thương mại chung" (chuẩn Mỹ), kết quả chỉ dùng tham khảo. Playbook đến được AI qua gói kỹ năng `ap-dung-so-tay-phap-ly` (bản sao trong `references/`), kỹ năng này đưa playbook vào yêu cầu trước khi rà (QD-HT-49).

## 2. Playbook: cốt lõi của việc rà soát

Playbook là bảng vị trí của công ty cho từng loại điều khoản, mỗi điều khoản ba dòng:

| Dòng | Nghĩa |
|---|---|
| **Vị trí chuẩn** | Điều khoản công ty muốn có |
| **Khoảng chấp nhận** | Có thể đồng ý mà không cần xin ý kiến cấp trên |
| **Ngưỡng leo thang** | Gặp là phải chuyển người có thẩm quyền hoặc luật sư ngoài |

Playbook của hồ sơ: `legal.local.md` cùng thư mục (PLDA-TT-16); bản dùng khi rà là bản sao trong gói kỹ năng `ap-dung-so-tay-phap-ly`. Vị trí trong playbook là **tài liệu công ty** (00-QUY-CHE mục 12): chỉ điền và cập nhật qua phiếu có anh xác nhận. Ô còn `[ĐIỀN]` nghĩa là chưa có vị trí; khi rà gặp ô trống thì ghi "chưa có vị trí chuẩn", không tự đặt.

## 3. Trình tự rà soát

1. **Nhận văn bản** — tệp, đường dẫn hoặc văn bản dán; ghi tên, các bên, ngày bản.
2. **Hỏi ngữ cảnh** (chỉ bốn điều; thiếu thì làm với giả định và ghi rõ): công ty là bên nào · hạn chót · trọng tâm cần soi · bối cảnh thương mại (giá trị, quan hệ, tầm quan trọng).
3. **Nạp playbook**; không có → nói rõ, đề nghị lập hoặc rà theo chuẩn chung có ghi chú.
4. **Đọc trọn hợp đồng trước khi gắn cờ.** Các điều khoản tương tác với nhau (một điều khoản bồi thường không giới hạn có thể được một điều khoản giới hạn trách nhiệm rộng kéo lại). Xác định loại hợp đồng và bên nào có lợi ở mỗi điều khoản.
5. **Đối chiếu từng điều khoản** với playbook: có · không có · khác thường; ghi điều khoản gốc (số điều) và vị trí playbook.
6. **Phân loại** theo mục 5. **Đề xuất sửa** theo mục 6 cho mọi mục VÀNG và ĐỎ.
7. **Tóm tắt tác động**: mức rủi ro chung, 3 vấn đề lớn nhất, chiến lược đàm phán (mục 7), yếu tố thời gian.

## 4. Danh mục điều khoản rà tối thiểu

Mỗi điều khoản ghi: có hay không; nội dung chính; đối xứng hay một chiều; điểm cần soi.

| Nhóm | Điểm cần soi |
|---|---|
| Phạt vi phạm, bồi thường thiệt hại, giới hạn trách nhiệm | Mức trần, cách tính, đối xứng, loại thiệt hại loại trừ, ngoại lệ của trần; đối chiếu giới hạn luật định với thư viện |
| Bồi hoàn (indemnity) | Phạm vi, đối xứng, có trần không, thủ tục thông báo, quyền kiểm soát việc giải quyết khiếu nại |
| Sở hữu trí tuệ | Quyền có sẵn mỗi bên giữ; quyền phát sinh; phạm vi cấp quyền; điều khoản "góp ý" cấp quyền ngầm |
| Bảo mật, dữ liệu cá nhân | Phạm vi thông tin mật, thời hạn, ngoại lệ chuẩn (mục 8), nghĩa vụ về dữ liệu cá nhân theo pháp luật Việt Nam (đối chiếu thư viện) |
| Cam đoan, bảo đảm | Phạm vi, loại trừ, thời hạn còn hiệu lực sau khi hết hợp đồng |
| Thời hạn, chấm dứt | Thời hạn, gia hạn tự động và thời hạn báo trước, chấm dứt đơn phương, chấm dứt do vi phạm (thời gian khắc phục), hậu quả chấm dứt, điều khoản còn hiệu lực |
| Luật áp dụng, giải quyết tranh chấp | Luật, tòa án hay trọng tài (trung tâm, quy tắc, địa điểm, ngôn ngữ), thủ tục thương lượng trước |
| Ngôn ngữ, bản ưu tiên | Hợp đồng song ngữ: bản nào ưu tiên khi khác nhau; thuật ngữ hai bản có khớp không |
| Thẩm quyền ký, hiệu lực | Người ký đúng thẩm quyền, điều kiện hiệu lực, phê duyệt nội bộ cần có |
| Chuyển giao, thay đổi kiểm soát | Cần đồng ý không, ngoại lệ |
| Bất khả kháng | Phạm vi, nghĩa vụ thông báo, quyền chấm dứt |
| Thanh toán | Thời hạn, lãi chậm trả, thuế, điều chỉnh giá |
| Bảo hiểm | Loại, mức tối thiểu, chứng nhận |
| Điều khoản ẩn ngoài mục đích hợp đồng | Không cạnh tranh, không lôi kéo nhân sự, độc quyền, cấp quyền SHTT — nhất là trong NDA (mục 8) |

## 5. Phân loại ba mức

| Mức | Khi nào | Hành động |
|---|---|---|
| **XANH — chấp nhận** | Bằng hoặc tốt hơn vị trí chuẩn; khác biệt nhỏ, hợp lý thương mại, không tăng rủi ro đáng kể | Ghi nhận, không đàm phán |
| **VÀNG — đàm phán** | Ngoài vị trí chuẩn nhưng trong khoảng chấp nhận; phổ biến trên thị trường nhưng không phải ý công ty | Đề xuất sửa cụ thể · phương án lùi · ước tính tác động nếu chấp nhận nguyên trạng |
| **ĐỎ — leo thang** | Ngoài khoảng chấp nhận, chạm ngưỡng leo thang, hoặc rủi ro trọng yếu | Nêu rủi ro cụ thể · vị trí thị trường thông thường · ước tính mức lộ · đường chuyển cấp; không ký khi chưa xử lý |

Khi playbook chưa có vị trí cho điều khoản đang xét: xếp VÀNG kèm ghi chú "chưa có vị trí chuẩn", để anh quyết.

## 6. Mẫu đề xuất sửa (mỗi mục VÀNG, ĐỎ)

```
Điều khoản: [số điều, tên]
Nguyên văn hiện tại: "[trích đúng]"
Đề xuất sửa: "[câu chữ cụ thể, sẵn sàng chèn; phần thêm in đậm, phần bỏ ghi rõ]"
Lý do (gửi được cho đối tác): [1–2 câu, chuyên nghiệp]
Ưu tiên: Bắt buộc / Nên có / Có thì tốt
Phương án lùi: [nếu đối tác không nhận đề xuất chính]
```

Nguyên tắc: cụ thể, không chung chung; chắc ở điểm cốt lõi nhưng hợp lý thương mại (đề xuất quá gắt làm chậm việc); điều chỉnh giọng theo quan hệ (đối tác mới, chiến lược hay nhà cung cấp thường).

## 7. Ưu tiên đàm phán ba tầng

| Tầng | Nghĩa | Ví dụ loại vấn đề |
|---|---|---|
| 1 — Bắt buộc | Không có thì không đi tiếp | Trách nhiệm không giới hạn hoặc trần quá thấp; thiếu nghĩa vụ bảo vệ dữ liệu khi có dữ liệu cá nhân; điều khoản SHTT đe dọa tài sản cốt lõi; trái quy định pháp luật |
| 2 — Nên có | Ảnh hưởng rủi ro đáng kể, còn chỗ thương lượng | Mức trần trong khoảng; phạm vi và tính đối xứng của bồi hoàn; linh hoạt chấm dứt; quyền kiểm tra |
| 3 — Có thì tốt | Nhượng được để đổi lấy tầng 2 | Luật áp dụng ưu tiên (khi phương án khác chấp nhận được); thời hạn báo trước; cải thiện định nghĩa; chứng nhận bảo hiểm |

Chiến lược: mở bằng tầng 1; đổi tầng 3 lấy tầng 2; không nhượng tầng 1 khi chưa chuyển cấp.

## 8. Sàng lọc nhanh NDA

Chạy 10 nhóm kiểm, rồi xếp mức:

1. **Cấu trúc:** song phương hay đơn phương, đúng chiều với quan hệ chưa; là NDA độc lập hay điều khoản bảo mật trong hợp đồng lớn.
2. **Định nghĩa thông tin mật:** không quá rộng ("mọi thông tin dù có đánh dấu hay không"); yêu cầu đánh dấu (nếu có) làm được; không gộp thông tin công khai hay tự phát triển vào thông tin mật.
3. **Nghĩa vụ bên nhận:** mức cẩn trọng hợp lý; chỉ dùng cho mục đích đã nêu; chỉ tiết lộ cho người cần biết và bị ràng buộc tương tự; không có nghĩa vụ bất khả thi.
4. **Ngoại lệ chuẩn, phải đủ cả năm:** đã công khai không do lỗi bên nhận · đã biết trước · tự phát triển độc lập · nhận hợp pháp từ bên thứ ba · buộc tiết lộ theo pháp luật (có báo trước khi luật cho phép).
5. **Tiết lộ được phép:** nhân viên cần biết; nhà thầu, tư vấn có ràng buộc tương tự; công ty liên kết nếu cần; theo yêu cầu pháp luật.
6. **Thời hạn:** thời hạn thỏa thuận và thời hạn bảo mật sau khi hết hợp lý; không vô thời hạn (trừ bí mật kinh doanh có lý do).
7. **Trả lại, tiêu hủy:** khi kết thúc hoặc khi yêu cầu; có ngoại lệ lưu giữ theo pháp luật, lưu trữ nội bộ; chứng nhận tiêu hủy là đủ.
8. **Chế tài:** thừa nhận biện pháp khẩn cấp là bình thường; không có phạt định trước; áp dụng như nhau cho hai bên.
9. **Điều khoản không thuộc NDA — gặp là ĐỎ:** không lôi kéo nhân sự; không cạnh tranh; độc quyền; đứng yên (standstill) ngoài bối cảnh M&A; residuals rộng; cấp quyền SHTT; quyền kiểm toán không giới hạn.
10. **Luật và cơ quan giải quyết tranh chấp:** hợp lý, nhất quán, phù hợp playbook.

| Mức | Điều kiện |
|---|---|
| XANH | Đúng chiều; đủ năm ngoại lệ; thời hạn trong khoảng chuẩn; không có điều khoản nhóm 9; luật áp dụng hợp lý; chế tài chuẩn; định nghĩa hợp lý → ký theo thẩm quyền thường |
| VÀNG | Một vài lệch nhỏ sửa được trong một vòng (định nghĩa hơi rộng; thời hạn dài hơn chuẩn nhưng trong thị trường; thiếu một ngoại lệ dễ thêm; residuals hẹp; lệch nhẹ về đối xứng; thiếu ngoại lệ lưu giữ) |
| ĐỎ | Sai chiều; thiếu ngoại lệ then chốt; có điều khoản nhóm 9; thời hạn vô lý; định nghĩa bao trùm thông tin công khai; phạt định trước; văn bản thực ra không phải NDA (có điều khoản thương mại) → không ký, đàm phán hoặc đưa mẫu của công ty |

## 9. Mẫu đầu ra báo cáo rà soát

```
## Tóm tắt rà soát
Văn bản · Các bên và vai trò · Công ty là bên · Hạn · Căn cứ rà (playbook / chuẩn chung)
## Phát hiện chính — 3–5 vấn đề lớn nhất, có mức XANH/VÀNG/ĐỎ
## Từng điều khoản
### [Nhóm điều khoản] — [mức]
Hợp đồng ghi · Vị trí playbook · Lệch gì · Tác động thực tế · Đề xuất sửa (VÀNG, ĐỎ)
## Chiến lược đàm phán — ưu tiên, điểm nhượng
## Việc tiếp theo
```

Hợp đồng dài (trên 50 trang): rà các phần trọng yếu trước, rồi rà đủ. Văn bản không phải tiếng Việt: ghi rõ ngôn ngữ, hỏi có cần rà trên bản gốc hay bản dịch.

## 10. Kiểm tra trước khi ký

Dùng khi hợp đồng hoặc NDA đã chốt nội dung và chuẩn bị trình ký. Mỗi dòng ghi Đạt, Không đạt hoặc Không áp dụng, kèm bằng chứng. Còn dòng Không đạt thì chưa trình ký.

| # | Kiểm tra | Bằng chứng |
|---|---|---|
| 1 | Bản trình ký là bản cuối đã thống nhất: không còn chỗ đánh dấu sửa, bình luận, chỗ trống chưa điền | So với bản thống nhất cuối (thư, biên bản đàm phán) |
| 2 | Đủ phụ lục và tài liệu đính kèm mà hợp đồng dẫn tới; số trang, số phụ lục khớp | Danh mục phụ lục |
| 3 | Tên, mã số doanh nghiệp, trụ sở, người đại diện của các bên khớp đăng ký doanh nghiệp | Kết quả tra cứu, ngày tra |
| 4 | Người ký có thẩm quyền: là người đại diện theo pháp luật, hoặc có giấy ủy quyền còn hạn, đúng phạm vi | Điều lệ, giấy ủy quyền |
| 5 | Đã có phê duyệt nội bộ khi giá trị hoặc loại giao dịch phải phê duyệt theo Điều lệ, quy chế; giao dịch với bên có liên quan được xem riêng | Nghị quyết, quyết định phê duyệt |
| 6 | Hình thức: luật chuyên ngành có buộc công chứng, chứng thực, đăng ký không. Đối chiếu văn bản gốc tại thời điểm ký, không kết luận theo trí nhớ | Căn cứ đã tra, ngày tra |
| 7 | Hợp đồng song ngữ: hai bản khớp nhau, có điều khoản bản ưu tiên | Bảng đối chiếu |
| 8 | Ngày ký, ngày hiệu lực, số bản, số bản mỗi bên giữ; cách ký (ký tay, đóng dấu, ký nháy hoặc đóng dấu giáp lai, ký số) theo thỏa thuận và quy chế công ty | Ghi trong phiếu trình ký |
| 9 | Các mục VÀNG, ĐỎ của báo cáo rà soát đã được xử lý, hoặc người có thẩm quyền đã chấp nhận rủi ro (Sổ tay 7.7, Nhóm 1) | Báo cáo rà soát, ý kiến phê duyệt |

Kết quả: Sẵn sàng trình ký, hoặc Phải bổ sung (liệt kê). AI không trình ký và không gửi bản ký cho đối tác.

## 11. Nối với Sổ tay và nghiệm thu

- Mức tin cậy của từng nhận định theo Sổ tay 3.6; kết luận về tính hợp pháp của một điều khoản theo mức cơ sở Sổ tay 7.8 (Đủ cơ sở · Chưa đủ cơ sở · Có tranh luận).
- Mục ĐỎ và mọi quyết định ký, chấp nhận rủi ro thuộc Nhóm 1 chuyển cấp (Sổ tay 7.7).
- Báo cáo rà soát trước khi gửi đi kiểm theo CHUNG-TT-01 mục 4 (Giao được · Giao kèm lưu ý · Phải sửa).

## 12. Nguồn

Chắt lọc từ `legal/skills/review-contract`, `triage-nda`, `legal-response`, `signature-request` (mục 10, PĐX-2026-056) của `anthropics/knowledge-work-plugins` (commit 2574e29, 27/10/2026); bản gốc tại `RAW\tai-lieu\knowledge-work-plugins_2026-10-27_2574e29\`. Phần danh mục điều khoản được viết lại cho bối cảnh hợp đồng Việt Nam và song ngữ; không có căn cứ pháp luật cụ thể nào được chép từ nguồn.
