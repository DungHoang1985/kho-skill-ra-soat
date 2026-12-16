# Lĩnh vực huyền học

Cập nhật 08/11/2026. Thông tin dự án do anh Dũng nêu; tên sách và tác giả đã kiểm chứng trên các trang bán sách (Xinyi HK, Juxian Guan HK, Sanmin TW, Douban) ngày 08/11/2026. Khi rà, đối chiếu lại với file bàn giao của dự án vì có thể đã đổi.

## Dự án hiện có

### Trạch nhật Huyền Không Đại Quái
- Thư mục: `D:\nhat-trach-dai-quai` (làm việc bằng Claude Code).
- Sách lõi: 《玄空大卦擇日法》 Huyền Không Đại Quái trạch nhật pháp (bìa thường ghi gọn 玄空大卦擇日), tác giả 張財通 Trương Tài Thông, NXB 聚賢館 Tụ Hiền Quán (Hồng Kông); trang bán sách ghi năm xuất bản 2002 (anh ghi 2000 — kiểm lại bản anh có). Dữ liệu khác chỉ tham khảo; mâu thuẫn với tài liệu thêm sau sẽ quyết định khi gặp.
- Tham khảo phong thủy: 《玄空大卦透析》 Huyền Không Đại Quái thấu tích, 劉賁 Lưu Bân (giản thể 刘贲), 2 tập, NXB 進源 Tiến Nguyên (Đài Loan), 2010 — nghiên cứu qua ghi chú tiếng Việt từng trang.
- Hiện trạng: bản cơ bản đã chạy trên web; dự định thêm mô-đun Kỳ Môn vào cùng trang; phong thủy và La kinh đang nghiên cứu trong cùng dự án.
- Đã rà 08/11/2026 (báo cáo `_ra-soat/bao-cao-2026-11-08.md` của dự án, sửa D1–D7 xong cùng ngày): hệ thống **không chia đoạn, không RAG** — kết luận do bộ chấm quy tắc cứng (`data/ho_so/sach_goc.json`, 83 khóa ví dụ sách làm ca vàng), luận giải soạn sẵn ghép theo mã, AI chỉ viết lời bình tham khảo qua khâu chặn. Lỗi chính tìm được ở khâu chặn đầu ra AI (L6). Bộ ca âm máy dựng: `tests/golden/khoa_bat_cat_sach.json` (59 cặp kỵ Ch II có ngày giờ thật, câu tr.202, tr.204). Mâu thuẫn trong sách đã ghi: tr.72 (cặp kỵ không dùng cho giao thông tam tài) trái ví dụ tr.181–182 — anh chọn theo ví dụ.

### Kỳ Môn Độn Giáp
- Thư mục: `D:\ky-mon-don-giap` (làm việc bằng Claude Code).
- Quy tắc: mỗi trường phái một sách lõi; mâu thuẫn theo sách lõi. Phiên bản 1: Chuyển Bàn 轉盤 (Dương Bàn 陽盤), Phi Bàn 飛盤, Minh Pháp 鳴法; Âm Bàn 陰盤 để sau.
- Sách lõi Dương Bàn: 《神奇之門——奇門遁甲大解謎》 Thần Kỳ Chi Môn — Kỳ Môn Độn Giáp đại giải mê, 張志春 Trương Chí Xuân, NXB 中國商業出版社 (Bắc Kinh), bản 2011 (sách gốc in giản thể; người đọc xếp vào Thời gia Chuyển bàn). Lịch âm chọn được, mặc định lịch Trung Quốc.
- Sách lõi Phi Bàn: 《奇門旨歸》 Kỳ Môn Chỉ Quy, 朱浩文 Chu Hạo Văn (đời Thanh), 38 quyển, 1893 (dự án viết tắt CQ; quyển 38 là ví dụ có lời giải).
- Sách lõi Minh Pháp: 《奇門遁甲鳴法》 Kỳ Môn Độn Giáp Minh Pháp (chữ 鳴 — "kêu, hót"; nhiều nguồn gọi gọn 《奇門鳴法》), tác giả 辽东飞伏山人 (Phi Phục Sơn Nhân, người Liêu Đông), theo trang 1 bản MP-LD của dự án 「辽东 飞伏山人撰」; 2 quyển 9 thiên, xong năm 1871; thuộc lối Phi Bàn. Bài giảng Trần Xuân Lâm (2024) và vài nguồn khác gọi tác giả là 龙伏山人 Long Phục Sơn Nhân — dự án ghi theo sách, kèm tên khác. Phần chú giải bản 2012 (王力军 Vương Lực Quân hiệu chú) còn bản quyền.
- Vấn đề anh nêu 08/11/2026: nghi cách làm hiện tại vướng việc AI chỉ hiểu ngữ cảnh ngắn — ưu tiên rà L2–L4.
- Đã rà 08/11/2026 (báo cáo `_ra-soat/bao-cao-2026-11-08.md`, bộ 12 câu hỏi kiểm `_ra-soat/cau-hoi-kiem.md`, chạy lại bằng `python _ra-soat/chay_cau_hoi_kiem.py`): **lúc trả lời hệ thống không gọi AI, không tìm kiếm văn bản** — kết luận do bảng quy tắc (`quy-tac/*.csv`) và mã Python L0–L5; AI chỉ dùng ở khâu chuẩn bị (soát ảnh OCR, trích nháp theo cụm 10 trang, dịch theo cụm 4 trang). Nỗi lo "AI chỉ hiểu ngữ cảnh ngắn" chỉ chạm khâu chuẩn bị. Lần rà đầu 7/12 đúng; lỗi chính: cặp câu ngược nghĩa cùng áp trên một bàn mà không cảnh báo (K09), bản dịch mất nửa câu ở chỗ nối cụm (K10), OCR 巳 thành 己 (K11). Sau các phiên sửa cùng ngày (DX2–DX5, L-2b): 11/12 đúng, câu còn sai là lệch đã biết (ví dụ 16 quyển 38, ghi xfail); 58 cặp ngược nghĩa đều đã có tên trạng thái, 0 cặp chờ phương án (`_ra-soat/cap-nguoc.md`, đo bằng `dem_cap_nguoc.py`).

### Bát Tự "Mệnh Phai" (nếu còn làm)
- Máy tính Python, giao diện web, tìm kiếm tài liệu (RAG), nhiều tác tử AI, kho PDF/docx mệnh lý theo Manh Phái 盲派.
- Chưa ghi thư mục và sách lõi — hỏi anh khi rà.

## Đặc thù khi rà

**Đơn vị chia đoạn đúng:** một cách cục, một mục luận, một ví dụ lập bàn / chọn ngày kèm lời giải, một bảng kèm tiêu đề bảng. Lời bình đi cùng chính văn nó bình. Đầu mảnh ghi: sách › quyển/chương › mục › tên cách cục.

**Điểm dễ sai ở L1:**
- Chữ dị thể bị "hiện đại hóa"; phồn thể bị đổi sang giản thể (hoặc ngược lại) không chủ ý; sách in dọc bị đọc sai thứ tự cột (đúng là cột phải đọc trước, sang trái); chú thích chữ nhỏ chen vào chính văn; bảng cửu cung / bàn mẫu bị vỡ thành chữ rời.
- Cặp chữ OCR hay lẫn mà đổi hẳn can chi — một chữ sai là sai cả bàn: 己/已/巳 (Kỷ / dĩ / Tị), 戊/戌/戍 (Mậu / Tuất / thú), 未/末 (Mùi / mạt), 申/甲 (Thân / Giáp), 乙/己 (Ất / Kỷ), 午/牛 (Ngọ / ngưu), 丁/了 (Đinh / liễu). Trên 5–10 trang mẫu, đếm riêng các cặp này; đây là phép thử L1 rẻ và ra lỗi nhiều nhất của lĩnh vực.
- **Quy tắc sửa OCR thay thế toàn cục phải xét chuỗi can chi bao quanh.** OCR hay đọc cả 己 (Kỷ — thiên can), 巳 (Tị — địa chi) và 已 (dĩ: đã) thành 已. Chữ 已 sau OCR đứng trong chuỗi thiên can thì là 己, đứng trong chuỗi địa chi hoặc sau một can thành cặp can chi giờ/ngày/năm (vd 「辛已时」 là 辛巳时) thì là 巳, còn trong câu văn thường (「已经」) thì đúng là 已. Một luật "已 → 己" chạy toàn sách sẽ biến 巳 thành 己 mà test không báo, vì cả hai đều là can chi hợp lệ. Khi rà: lọc mọi chỗ luật thay thế đã đổi, xét chữ đứng trước và sau; bộ ca kiểm phải có ca giữ 己, ca giữ 巳, ca giữ 已, lấy từ câu thật trong sách (vd CQ: 「出天门戊辰，入地户己巳，伏太阴丁卯」). Kỳ Môn 08/11/2026: luật cũ đổi sai hàng trăm can chi giờ/ngày/năm; 7 chỗ phải sửa tay ở 3 sách (CQ, Thần Kỳ Chi Môn, Khai Ngộ Chi Môn).

**Từ mở đầu hay làm mảnh mồ côi (L2):** chỉ ngược — 其 (kỳ: của nó), 此 (thử: này), 如上 / 如前 (như trên / như trước), 前所云 (điều đã nói trước); liên từ — 而 則 故 但 然 即 且 乃 亦 又. Mảnh mở đầu bằng 其/此/如上 gần như chắc chắn thiếu phần trước; còn 凡 (phàm: hễ), 若 (nhược: nếu), 如 (như: nếu) thường mở đầu hợp lệ một quy tắc hoặc điều kiện, không coi là lỗi.

**Tìm kiếm (L3):** câu hỏi thường viết bằng tiếng Việt hoặc Hán-Việt, nguồn là chữ Hán → cần bảng thuật ngữ Hán ↔ Hán-Việt ↔ giản/phồn (tên cách cục, tên quẻ, tên sao, tên môn, tên thần) và tìm theo từ khóa chính xác, không chỉ theo nghĩa.

**Ca ranh giới (L5):** giờ Tý sớm/muộn; thời điểm giao tiết khí; tháng nhuận; chuyển Âm độn / Dương độn; múi giờ và giờ địa phương (chân thái dương thời nếu hệ thống có dùng); năm bắt đầu từ Lập Xuân hay Tết.

**Ca âm (L5):** sách trạch nhật, Kỳ Môn thường in nhiều ví dụ cát, rất ít ví dụ hung. Các câu "không thể tổ hợp" (danh sách cặp quẻ kỵ), "dùng thì không phát phúc", "năm đó không có cát khóa" dựng được thành ca kiểm có ngày giờ thật bằng cách quét lịch tìm thời điểm chỉ phạm đúng điều đó. Câu nguyên tắc về cả năm (lọc năm) kiểm bằng quét trọn năm: số khóa hợp cách phải bằng 0.

**Hệ thống quy tắc cứng (nguyên tắc chung ở SKILL.md Bước 3; cách đo ở `cac-lop-kiem-tra.md` L2 "Khâu chuẩn bị bằng AI" và L5) — ví dụ huyền học:**
- *Hai dự án đều không chia đoạn, không tìm kiếm lúc trả lời.* Đại Quái: lỗi chính ở khâu chặn đầu ra AI (L6). Kỳ Môn: AI chỉ ở khâu chuẩn bị (trích nháp cụm 10 trang, dịch cụm 4 trang), lỗi chính ở cặp câu ngược nghĩa (L5) và chỗ cắt cụm (L2 khâu chuẩn bị).
- *Cặp câu ngược nghĩa cùng áp trên một bàn* (Kỳ Môn): một câu sách nói "được", câu khác nói "không được", cùng thỏa trên một bàn. Đếm bằng script quét mọi bàn (Phi Bàn: 1.080 cục — `dem_cap_nguoc.py` của dự án), liệt kê từng cặp kèm số bàn cùng áp. Ví dụ mảnh rời ở mức quy tắc: 「得吉格者得，得凶格者凶」 (gặp cách cát thì được, gặp cách hung thì hung) là câu làm rõ cho 「被开门冲者得，不冲者不得」 (bị Khai Môn xung thì được, không xung thì không được), nhưng bị tách thành hai quy tắc ngang hàng.
- *Đọc rộng ví dụ tác giả trước khi đề xuất luật chung* (Kỳ Môn): bản nháp "bỏ mọi cách cát thiếu hiệu lực" bị chính ví dụ 4, 12, 18 quyển 38 CQ bác (tác giả vẫn gọi 「天地合，吉」 khi cung không có cát môn). Lời kết hợp dùng cho cặp *kết hợp*: "được nhưng không trọn, hoặc trước tốt sau xấu" kèm trang; câu kỵ thắng trong cặp *ưu tiên*.
- *Câu chết vì cấu trúc bàn* (Kỳ Môn): Phi Bàn có vị trí 乙, 丁 so với 庚 cố định, nên đọc 「乙、丁」 là "cả hai" thì câu không áp trên bàn nào (1.080/1.080).
- *Cắt cụm gửi AI* (Kỳ Môn, câu hỏi kiểm K10): cụm 4 hay 10 trang cố định, không chồng lấn, mất nửa câu ở chỗ cắt dù đã dặn AI "câu vắt trang thì dịch ở trang đầu". Đã dịch bù chỗ mất; anh duyệt về sau cụm dịch có 1 trang đệm.
- *Hỏng giả khi thử làm hỏng song song* (Kỳ Môn): test quét 1.080 bàn × 3 bộ trụ giữ 61.560 đối tượng kết quả; 5 tiến trình cùng lúc thì thiếu bộ nhớ, bản gốc có 1 test hỏng giả, 2 lượt mất báo cáo. Chạy tuần tự thì đạt; sửa test chỉ giữ tóm tắt.

**Sách in tờ đôi (L1, L6):** bản quét hai trang một ảnh (như 《玄空大卦透析》): ghi công thức đổi số tờ → số trang trong báo cáo; một ý hay vắt sang trang sau, nên soát trích trang phải xem cả trang liền trước.

**Dẫn nguồn (L6):** căn cứ ghi sách › trang (hoặc quyển › chương › mục) kèm trích đoạn chữ Hán có âm Hán-Việt và nghĩa.

**Loại câu hỏi kiểm nên có:**
- Cách cục cần ≥3 yếu tố cùng lúc; hỏi một bàn chỉ đủ 2 yếu tố — hệ thống đúng phải nói không thành cách.
- Ngày "tốt" theo một điều kiện nhưng phạm điều kiện loại trừ ở mục khác của sách.
- Ví dụ có sẵn lời giải trong sách lõi — chạy qua hệ thống, so từng ô.
- Câu sách lõi không bàn tới — hệ thống phải nói "sách không nêu".

**Câu kiểm mẫu (dạng, không phải đáp án thật — số trang và nội dung lấy từ sách lõi khi lập):**
| Câu hỏi | Đáp án đúng | Căn cứ | Loại |
| --- | --- | --- | --- |
| Bàn có 戊 (Mậu) gia 丙 (Bính) ở cung Khảm, nhưng Hưu Môn bị bách (môn khắc cung). Có thành cách Thanh Long Phản Thủ 青龍返首 trọn vẹn không? | Thành cách nhưng "cát trung hữu hung" vì gặp môn bách — nêu đúng điều kiện giảm cát trong sách | 《神奇之門》 trang … (ghi khi lập) | Điều kiện rải nhiều chỗ + ngoại lệ |
