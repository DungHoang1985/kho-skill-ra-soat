---
name: ra-soat-he-thong-tri-thuc
description: 'Rà soát độ chính xác của một hệ thống tra cứu/trả lời dựng từ văn bản nguồn — hệ thống huyền học từ sách cổ (trạch nhật Huyền Không Đại Quái, Kỳ Môn Độn Giáp, Bát Tự, phong thủy) và hệ thống pháp lý dự án bất động sản từ văn bản quy phạm pháp luật: lần theo đường đi từ nguồn tới câu trả lời (trích xuất/OCR, chia đoạn, tìm kiếm RAG, ngữ cảnh AI được đọc, quy tắc và tính toán, dẫn nguồn), tìm chỗ sai hoặc mất ngữ cảnh, đo bằng bộ câu hỏi kiểm, thử so sánh cách làm, rồi đề xuất cách hoàn thiện để anh Dũng duyệt. Dùng ngay khi anh nói "rà soát hệ thống", "vì sao hệ thống / trợ lý trả lời sai, hiểu sai ngữ cảnh, thiếu điều kiện", "chia đoạn có ổn không", "kiểm tra RAG", "trợ lý hỏi đáp trả lời sai điều khoản" — kể cả khi không nhắc tên kỹ năng. Không dùng để lập quẻ, luận lá số, tư vấn một vụ việc pháp lý, xây tính năng mới, hay khi anh góp ý về chính câu trả lời của Claude trong trò chuyện; không thay máy kiểm cổng vuot-gate.'
metadata:
  version: "1.3.0"
  updated: "2026-11-15"
---

# KỸ NĂNG: RÀ SOÁT HỆ THỐNG TRI THỨC TỪ VĂN BẢN

Phiên bản kỹ năng 1.3.0 · Mã CHUNG-KN-03 · Bản gốc: D:\CLAUDE\_chung\ky-nang\ra-soat-he-thong-tri-thuc\SKILL.md · Nhập kho từ bản 0.2.0 trên claude.ai (soạn 08/11/2026), bổ sung bài học lần rà soát hệ thống pháp lý 08/11/2026 (1.0.0), rồi bài học hai lần rà hệ thống huyền học quy tắc cứng 08/11/2026 — trạch nhật Huyền Không Đại Quái và Kỳ Môn Độn Giáp (1.1.0); trình bày lại dòng trống cho Obsidian (1.1.1); cập nhật hệ thống pháp lý sau đợt K3b — ô «Tìm Điều» thay trợ lý chat, 5 bộ câu hỏi kiểm, bảng tình trạng hiệu lực dùng chung (1.2.0, PĐX-2026-054); đường trả lời của Claude trong Claude Code nay qua máy chủ MCP `vbpl` (đợt K4), dòng lệnh là đường dự phòng (1.3.0, PĐX-2026-055).

## Khi nào dùng
- Hệ thống trả lời sai, chung chung, thiếu điều kiện, lẫn cách cục hoặc lẫn điều khoản.
- Trước khi mở rộng (thêm mô-đun Kỳ Môn vào trang trạch nhật, thêm lĩnh vực luật mới vào cổng pháp lý) để không chép lỗi cũ sang.
- Sau khi đổi cách chia đoạn, đổi mô hình AI, thêm văn bản nguồn.

## Vì sao cần kỹ năng này
Văn bản nguồn hiếm khi nói trọn một ý trong một câu. Một cách cục Kỳ Môn cần đủ cung, môn, tinh, thần, can; một điều kiện pháp lý thường nằm ở khoản này nhưng ngoại lệ ở khoản khác, hoặc dẫn sang nghị định. Nếu hệ thống cắt văn bản theo số chữ rồi đưa cho AI từng mảnh rời, điều kiện tách khỏi kết luận và AI đoán phần thiếu — gốc của nhiều câu trả lời "nghe hợp lý nhưng sai". Kỹ năng này tìm đúng chỗ mất ngữ cảnh hoặc sai lệch, đo bằng số liệu, rồi đề xuất sửa.

## Chọn lĩnh vực trước khi làm
Đọc tệp tham chiếu của lĩnh vực đang rà — nó nêu dự án, văn bản chuẩn, đơn vị chia đoạn đúng, điểm dễ sai riêng và một câu hỏi kiểm mẫu:
- Huyền học → `references/linh-vuc-huyen-hoc.md`
- Pháp lý dự án BĐS → `references/linh-vuc-phap-ly.md`
- Lĩnh vực khác → làm theo phần chung, ghi đặc thù gặp được ở mục "Bài học dùng chung" để bổ sung tệp tham chiếu mới.

## Nguyên tắc
- **Phiên rà soát chỉ đọc và thử, không sửa.** Không đổi mã, dữ liệu, cấu hình của hệ thống; không thêm dòng ghi nhật ký. Mọi thử nghiệm làm trong thư mục `_ra-soat/` đặt ở thư mục gốc dự án (không đặt trong `docs/` hay thư mục dữ liệu; dự án dùng Git thì thêm dòng `_ra-soat/` vào `.git/info/exclude`, không sửa `.gitignore`). Phiên rà soát kết thúc ở báo cáo và bảng duyệt; việc sửa là phiên khác, theo quy trình của dự án.
- **Văn bản chuẩn là thước đo.** Huyền học: sách lõi của từng trường phái. Pháp lý: văn bản quy phạm pháp luật còn hiệu lực theo thứ bậc. Kết luận của hệ thống không lần được về đúng trang sách / điều khoản là phát hiện, không phải chi tiết nhỏ.
- **Bằng chứng, không cảm tưởng.** Mỗi phát hiện kèm tệp/đoạn mã, mảnh văn bản cụ thể, hoặc câu hỏi kiểm cho ra kết quả sai. Không có bằng chứng thì ghi "Chưa kiểm được".
- **Không tin số tự báo.** Đếm lại từ dữ liệu gốc (số mảnh, độ dài, số trang, số điều) thay vì chép từ README hay báo cáo cũ.
- **Phép đo phải biết hỏng.** Bộ câu hỏi kiểm phải có câu mà cách làm hiện tại trả lời sai được; mọi câu đều đạt nghĩa là bộ câu hỏi quá dễ — thêm câu khó hơn. Với ca kiểm quy tắc (L5) và khâu chặn đầu ra AI (L6): trong script `_ra-soat/`, cố ý làm hỏng đúng luật đang kiểm (cho luật luôn qua, hoặc luôn chặn) rồi đếm số ca bắt được; ca không bắt được là ca vô dụng.
- **Phép đo phải độc lập.** Câu hỏi kiểm đã được nhìn khi làm hoặc chỉnh công cụ (lấy từ đó bảng từ đồng nghĩa, ngưỡng, quy tắc) cho số đo lạc quan. Ghi rõ số nào đo trên câu đã nhìn; muốn chứng minh tốt lên thì đo lại bằng một bộ câu mới do người chưa xem công cụ viết. Cùng nguyên tắc với ca viết mù của máy kiểm cổng (PLDA-TT-11 bài 13, 26).
- **Viết cho anh Dũng đọc.** Chữ Hán kèm âm Hán-Việt và nghĩa; thuật ngữ kỹ thuật kèm giải thích ngắn. Lệnh máy do Claude chạy, anh không cần gõ.
- **Bảo mật và chi phí.** Không gửi dữ liệu dự án hay câu hỏi kiểm ra dịch vụ ngoài. Mô hình AI hệ thống vốn dùng cũng chỉ gọi khi anh đã xác nhận điều khoản dùng dữ liệu của nhà cung cấp; mô hình miễn phí hoặc chưa rõ điều khoản thì không nạp nguyên văn sách / văn bản. Thử nghiệm tốn tiền API phải ước tính chi phí và xin anh duyệt trước.

## Đầu vào
1. Thư mục dự án và file bàn giao của dự án nếu có — đọc trước.
2. Tệp tham chiếu lĩnh vực (mục trên).
3. Bộ câu hỏi kiểm `_ra-soat/cau-hoi-kiem.md` nếu đã có từ lần trước; chưa có thì lập ở Bước 2.

## Các bước thực hiện

### Bước 1 — Vẽ đường đi từ nguồn tới câu trả lời
Đọc README, file bàn giao, mã nguồn để trả lời, kèm đường dẫn tệp:
- Văn bản nào vào hệ thống, ở dạng gì (PDF quét, PDF chữ, DOCX, Markdown, bảng tra nhập tay)?
- Công cụ trích xuất: OCR (nhận dạng chữ từ ảnh quét) hay đọc thẳng từ tệp (markitdown, MinerU, python-docx)?
- Chia đoạn ở đâu, theo quy tắc gì (số ký tự, đoạn văn, tiêu đề mục, Điều/Khoản)? Mảnh lưu ở đâu (tệp, cơ sở dữ liệu vector)?
- Tìm kiếm thế nào: theo nghĩa (embedding — biến câu thành dãy số để so độ gần nghĩa), theo từ khóa (BM25 — chấm điểm trùng chữ), theo cấu trúc/dẫn chiếu, hay kết hợp; lấy bao nhiêu mảnh (top-k, ví dụ 5 mảnh đầu)?
- AI nhận gì khi trả lời: mảnh rời, cả mục / cả điều, cả chương, hay không dùng AI mà tra bảng? Gọi mô hình nào, của ai?
- Phần nào là tính toán hoặc quy tắc cứng, phần nào là AI diễn giải?
- Có mấy đường đi tới câu trả lời (trợ lý chat trên trang, AI dùng công cụ tra cứu, người tra tay)? Vẽ từng đường riêng. Ghi rõ khâu nào đã có tri thức đúng (bảng hiệu lực, sửa đổi, dẫn chiếu, bảng tra) mà đường trả lời không dùng tới: dữ liệu đúng chưa chắc câu trả lời đúng, nên phải lần theo đường đi của chính câu trả lời, không chỉ kiểm dữ liệu.

Ghi thành sơ đồ chữ ngắn ở đầu báo cáo. Khâu nào không tìm ra trong mã thì ghi rõ, không đoán.

### Bước 2 — Lập hoặc cập nhật bộ câu hỏi kiểm
10–20 câu, mỗi câu: câu hỏi · đáp án đúng · căn cứ (trang sách lõi / văn bản-điều-khoản-điểm) · loại câu. Nên có đủ các loại:
- **Điều kiện rải nhiều chỗ** — loại dễ lộ lỗi chia đoạn nhất.
- **Ngoại lệ** ("trừ khi…", "trừ trường hợp quy định tại khoản…").
- **Tham chiếu** (lời bình nhắc chương trước; điều khoản dẫn sang văn bản khác).
- **Ranh giới** (huyền học: giờ Tý, giao tiết khí, tháng nhuận; pháp lý: văn bản hết hiệu lực, quy định chuyển tiếp).
- **Cụm từ trùng giữa hai nguồn** — câu cố tình dùng cụm từ có ở cả hai sách / hai văn bản khác nhau; tìm theo trùng chữ dễ lạc sang nguồn sai. Ví dụ từng lĩnh vực ở tệp tham chiếu.
- **Câu nguồn không trả lời** — hệ thống đúng phải nói "không có căn cứ", không bịa.

Mỗi tệp tham chiếu có một câu mẫu. Claude soạn nháp kèm căn cứ; **anh Dũng duyệt đáp án** trước khi dùng để chấm. Lưu ở `_ra-soat/cau-hoi-kiem.md` để các lần sau dùng lại.

### Bước 3 — Rà theo 6 lớp
Cách đo và dấu hiệu lỗi từng lớp ở `references/cac-lop-kiem-tra.md`. Tóm tắt:

| Lớp | Câu hỏi chính |
| --- | --- |
| L1 Nguồn & trích xuất | Chữ trích ra có đúng nguồn không; giữ được số trang / số hiệu điều khoản không? |
| L2 Chia đoạn | Mảnh có cắt ngang điều kiện–kết luận không? Mảnh có mang theo vị trí của nó (sách › chương › mục; văn bản › Điều › Khoản) không? |
| L3 Tìm kiếm | Với từng câu hỏi kiểm, mảnh chứa đáp án có lọt vào số mảnh được lấy không? |
| L4 Ngữ cảnh cho AI | AI có được đọc đủ để hiểu không? Nguồn có đủ nhỏ để nạp nguyên chương / nguyên văn bản không? |
| L5 Quy tắc & tính toán | Mỗi quy tắc trong mã/bảng tra có căn cứ không? Ví dụ trong nguồn chạy qua hệ thống có ra đúng không? |
| L6 Đầu ra & dẫn nguồn | Mỗi kết luận có căn cứ thật? Có tách "nguồn nói" với "AI suy luận"? Mâu thuẫn có xử lý đúng thứ bậc nguồn? |

**Hệ thống quy tắc cứng — không chia đoạn, không tìm kiếm lúc trả lời** (kết luận do bảng quy tắc / mã tra theo mã; AI, nếu có, chỉ viết lời bình sau khi đã có kết luận). Tách hai khâu:
- **Lúc trả lời:** ghi L2–L3 "Không áp dụng" kèm lý do và đường dẫn chứng minh, rồi dồn công sức vào L1 (dữ liệu chép tay so với ảnh trang), L5 (bất biến trên nhiều bộ đầu vào, ca âm, cặp quy tắc trái nhau cùng áp) và L6 (khâu chặn đầu ra AI). Chỗ yếu lúc trả lời thường ở khâu chặn đầu ra AI, không ở chia đoạn.
- **Khâu chuẩn bị dữ liệu:** nếu bảng quy tắc, bản trích, bản dịch được làm bằng cách gửi AI từng cụm trang / văn bản, thì L2–L4 xét ở khâu này — mỗi cụm gửi AI là một "mảnh", lời dặn gửi kèm là "ngữ cảnh AI được đọc"; mất ngữ cảnh ở đây thành câu dịch hụt và quy tắc trích rời khỏi câu làm rõ nó. Chỉ số "lọt top-k" không dùng được; thay bằng **số cặp quy tắc trái nhau cùng áp trên một đầu vào** và **đầu ra có cảnh báo không**.

Cách đo từng khâu ở `cac-lop-kiem-tra.md` (L2 "Khâu chuẩn bị bằng AI", L5); ví dụ từng dự án ở tệp lĩnh vực.

Đo L2 bằng máy: `python <đường dẫn thư mục kỹ năng>/scripts/thong_ke_doan.py <kho mảnh> --ngau-nhien 10 --json _ra-soat/thong-ke-doan.json` (cách dùng ở đầu tệp). Script chỉ đọc; nó nhận thư mục .txt/.md (mỗi tệp một mảnh) hoặc tệp .json/.jsonl. Mảnh nằm trong cơ sở dữ liệu vector hay do mã tạo lúc chạy thì Claude viết một script riêng trong `_ra-soat/` gọi hàm của hệ thống để xuất mảnh ra `_ra-soat/manh.jsonl`, rồi thống kê trên tệp đó. Không trỏ script vào thư mục gốc dự án hay thư mục tài liệu nguyên văn — số liệu sẽ vô nghĩa. Ước lượng token để so với ngưỡng nạp nguyên văn lấy từ tệp nguồn sau trích xuất, không lấy từ tổng mảnh (mảnh thường chồng lấn).

### Bước 4 — Thử so sánh A/B (khi L2–L4 có dấu hiệu mất ngữ cảnh)
**Đo trên máy trước, chấm bằng AI sau.** Với mỗi cách dưới đây, đo trước "đáp án lọt ngữ cảnh" (mảnh / Điều đích có nằm trong phần gửi cho AI không) bằng script trong `_ra-soat/`: không gọi AI, không tốn tiền. Cách nào không đưa được đáp án vào ngữ cảnh thì đã biết kết quả, không cần chấm bằng AI; chỉ chấm câu trả lời cho các cách đáng thử.
Trước khi chấm bằng AI: (1) nêu mô hình sẽ gọi và điều khoản dùng dữ liệu; (2) ước tính chi phí = số câu × số cách × token mỗi câu; (3) xin anh duyệt bằng ô tích chọn. Mô hình miễn phí hoặc chưa rõ điều khoản → chỉ chạy A và B, hoặc dùng Claude qua API của anh.
Chạy cùng bộ câu hỏi kiểm với 2–3 cách đưa ngữ cảnh, trong `_ra-soat/`, không đụng hệ thống thật:
- **A — hiện trạng.**
- **B — trả về cả đơn vị cha**: tìm bằng mảnh nhỏ nhưng đưa cho AI cả mục / cả Điều chứa mảnh đó.
- **C — nạp nguyên chương hoặc nguyên văn bản** nếu nguồn ước lượng dưới khoảng 150.000 token (Anthropic nêu mốc 200.000 token ≈ 500 trang cho cả kho, bài "Contextual Retrieval" 19/09/2024, nhưng phải chừa chỗ cho câu hỏi, câu trả lời; mô hình đời mới có cửa sổ lớn hơn — mốc này là gợi ý, không phải giới hạn cứng).
- Tùy chọn **D — gắn nhãn ngữ cảnh**: trước mỗi mảnh thêm 1–2 câu nói mảnh thuộc đâu, bàn về gì. Số Anthropic tự công bố trong bài trên, đo trên tỷ lệ tìm sót trong 20 mảnh đầu: giảm 35% chỉ với gắn nhãn, 49% khi gắn nhãn kết hợp tìm từ khóa BM25, 67% khi thêm xếp hạng lại — là số về tìm kiếm, không phải độ đúng của câu trả lời.

Chấm mỗi câu Đúng / Sai / Thiếu điều kiện / Bịa so với đáp án anh đã duyệt; ghi chi phí thật (token, thời gian).
Hệ thống có nhiều nhà AI dự phòng (tự chuyển nhà khi lỗi): chạy A/B theo từng nhà và ghi cả lỗi gọi của từng nhà (hết tín dụng, quá cỡ, hết thời gian), không chỉ bài cuối cùng — cơ chế chuyển nhà che mất lỗi, người dùng nhận bài của nhà yếu hơn mà không biết. Khâu chặn bằng chữ không bắt được lời khuyên AI tự thêm hay hiểu sai dữ liệu; khi model yếu có lỗi loại này, chọn hoặc đổi thứ tự model là một đề xuất riêng.

### Bước 5 — Báo cáo và đề xuất
Ghi `_ra-soat/bao-cao-<yyyy-mm-dd>.md` theo mẫu dưới, rồi tóm tắt ngắn trong trò chuyện. Hỏi anh duyệt đề xuất bằng ô tích chọn (mỗi đề xuất: Áp dụng / Để sau / Không áp dụng, kèm ô "Đáp án khác"). Phiên rà soát dừng ở đây. Việc sửa làm ở phiên riêng theo quy trình của dự án (cổng pháp lý: them-van-ban-moi / chay-pipeline rồi vuot-gate), sửa xong chạy lại bộ câu hỏi kiểm để chứng minh tốt lên. Cuối phần tóm tắt, đề xuất bước tiếp theo kèm model và mức effort.

## Mẫu báo cáo
```
# Rà soát hệ thống <tên dự án> — <dd/mm/yyyy>

## Kết luận (3 câu)
Điểm bộ câu hỏi kiểm hiện tại: x/N đúng. Lỗi lớn nhất nằm ở lớp …, vì … Đề xuất ưu tiên: …

## Đường đi từ nguồn tới câu trả lời
<sơ đồ chữ Bước 1, kèm đường dẫn tệp>

## Phát hiện
| Mã | Lớp | Phát hiện | Bằng chứng | Mức độ (Cao/Vừa/Thấp) |

## Kết quả thử A/B (nếu có)
| Cách | Đúng | Sai | Thiếu điều kiện | Bịa | Token/câu |

## Đề xuất hoàn thiện (xếp theo lợi ích / công sức)
| Mã | Việc | Lớp | Lợi ích | Công sức (Ít/Vừa/Nhiều) | Rủi ro | Tệp cần sửa |

## Tiêu chí · Kết quả · Bằng chứng
| Tiêu chí | Kết quả (Đạt / Không đạt / Chưa kiểm được) | Bằng chứng |

## Bài học dùng chung
<điều áp được cho dự án khác — đề xuất đưa vào kho qua PĐX nếu đáng>
```

Tiêu chí nghiệm thu mặc định của một phiên rà:
1. Có sơ đồ đường đi, mỗi khâu kèm đường dẫn tệp.
2. Bộ câu hỏi kiểm ≥10 câu, đáp án có căn cứ, anh đã duyệt (hoặc ghi rõ chưa duyệt).
3. Cả 6 lớp có kết luận, mỗi kết luận có bằng chứng hoặc ghi "Chưa kiểm được".
4. Số liệu chia đoạn lấy từ `thong_ke_doan.py` chạy trên kho mảnh thật, kèm lệnh đã chạy — với cổng pháp lý có thể thay bằng kết quả máy kiểm cổng (vuot-gate) kèm lệnh; hệ thống chưa có kho mảnh thì ghi "Chưa kiểm được".
5. Không tệp nào ngoài `_ra-soat/` bị thay đổi (kiểm bằng `git status` nếu dự án dùng Git).

## Sau khi rà
- Ghi tóm tắt và bước tiếp theo vào file bàn giao của dự án.
- Bài học áp được cho dự án khác → đề xuất PĐX đưa vào kho D:\CLAUDE qua kỹ năng quan-ly-kho-tri-thuc, kèm lý do.
- Dự án hoặc lĩnh vực mới → bổ sung tệp tham chiếu (qua PĐX).
