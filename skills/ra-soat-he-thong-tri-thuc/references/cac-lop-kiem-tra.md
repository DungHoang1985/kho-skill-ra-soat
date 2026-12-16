# Sáu lớp kiểm tra — cách đo và dấu hiệu lỗi

Dùng ở Bước 3 của SKILL.md. Mỗi lớp: cần kiểm gì · cách đo · dấu hiệu lỗi · hướng sửa thường gặp. Đặc thù từng lĩnh vực (đơn vị chia đoạn đúng, từ nối, ca ranh giới) ở tệp `linh-vuc-*.md`.

## L1 — Nguồn và trích xuất
**Cần kiểm:** chữ đi vào hệ thống có đúng với nguồn, và giữ được vị trí (số trang, số hiệu điều khoản).
**Cách đo:** lấy ngẫu nhiên 5–10 trang/điều, ưu tiên chỗ khó (bảng, chú thích, chữ nhỏ, sách in dọc, biểu mẫu). So văn bản trích ra với bản gốc; đếm sai chữ, mất chữ, lẫn chú thích vào chính văn, mất số trang / số hiệu.
**Dấu hiệu lỗi:** thuật ngữ có trong nguồn mà tìm không ra; câu trả lời trích một câu không có trong nguồn.
**Hướng sửa:** luật sửa OCR kiểu thay thế toàn cục phải xét chữ đứng trước và sau (một chữ OCR có thể ứng với nhiều chữ đúng tùy ngữ cảnh — ví dụ can chi ở tệp huyền học); khi rà, lọc mọi chỗ luật đã đổi và đọc ngữ cảnh, bộ ca kiểm có ca phải đổi và ca phải giữ nguyên lấy từ câu thật. Đổi hoặc phối hợp công cụ trích xuất cho phần khó; giữ số trang, tiêu đề mục, số hiệu điều khoản làm siêu dữ liệu (thông tin đi kèm mỗi đoạn); sửa lỗi OCR bằng cách cho AI viết lại cả đoạn rồi so từng khối thay đổi với bản gốc và duyệt giữ/hoàn từng khối, không cho AI sửa lẻ từng chữ (cách làm "Rewrite, Then Veto" — EditVeto, arXiv 2611.05539 — đã ghi ở mục Ý tưởng tham khảo của danh sách theo dõi bản tin AI).

## L2 — Chia đoạn
**Cần kiểm:** mỗi mảnh có đủ ý để hiểu khi đứng một mình không.
**Cách đo:**
- Chạy `thong_ke_doan.py <kho mảnh> --ngau-nhien 10` (lệnh đầy đủ ở SKILL.md Bước 3; mảnh nằm trong cơ sở dữ liệu thì xuất ra `_ra-soat/manh.jsonl` trước).
- Đọc 10 mảnh ngẫu nhiên script in ra và 10 mảnh liên quan tới câu hỏi kiểm: có mở đầu giữa câu, mất chủ ngữ hoặc mất đối tượng của "này/đó/其 (kỳ)/此 (thử)", tách điều kiện khỏi kết luận, tách bảng khỏi tiêu đề bảng không?

**Dấu hiệu lỗi:** tỷ lệ mảnh kết thúc giữa câu cao; nhiều mảnh mở đầu bằng từ chỉ ngược (dấu hiệu mạnh) hơn là liên từ (dấu hiệu yếu — câu luật, câu sách vẫn mở đầu hợp lệ bằng "nếu", "凡", "若"); hệ số biến thiên độ dài (độ lệch chuẩn chia trung bình; 0 nghĩa là mọi mảnh dài bằng nhau) dưới 0,15 hoặc hơn nửa số mảnh dài xấp xỉ mảnh dài nhất — cả hai là dấu hiệu cắt theo số ký tự. Script chỉ gợi ý; kết luận phải dựa trên mảnh đã đọc bằng mắt.
**Hướng sửa:** chia theo đơn vị nghĩa của lĩnh vực; gắn đường dẫn vị trí (nguồn › chương › mục, hoặc văn bản › Điều › Khoản) vào đầu mảnh; cho phép mảnh dài khi ý dài; giữ liên kết từ mảnh tới đơn vị cha.

**Khâu chuẩn bị bằng AI (hệ thống quy tắc cứng, SKILL.md Bước 3):** khi dữ liệu được làm bằng cách gửi AI từng cụm trang / văn bản (trích quy tắc, dịch, tóm tắt), cụm là "mảnh" của khâu này.
- *Cần kiểm:* chỗ cắt cụm có làm mất câu không; lời dặn gửi kèm (L4 của khâu này) có đủ để AI xử lý câu vắt ranh giới không.
- *Cách đo:* viết script dò câu vắt qua ranh giới cụm (câu cuối cụm trước chưa có dấu kết câu), đối chiếu bản dịch / bản trích ở cả hai phía chỗ nối.
- *Dấu hiệu lỗi:* cắt theo số trang cố định, không chồng lấn → mất nửa câu ở chỗ cắt, dù đã dặn AI "câu vắt trang thì xử lý ở trang đầu".
- *Hướng sửa:* thêm 1 trang (hoặc một đoạn) đệm chồng lấn giữa hai cụm, hoặc cắt theo mục / theo Điều; xử lý bù những câu đã mất.

## L3 — Tìm kiếm
**Cần kiểm:** với mỗi câu hỏi kiểm, mảnh chứa đáp án có được lấy ra không.
**Cách đo:** chạy riêng bước tìm kiếm cho từng câu (script trong `_ra-soat/` gọi hàm tìm kiếm của hệ thống, không sửa hệ thống); ghi mảnh đúng đứng thứ mấy hoặc không có trong top-k (số mảnh hệ thống lấy ra, ví dụ 5). Tỷ lệ "lọt top-k" là chỉ số chính.
**Dấu hiệu lỗi:** hỏi bằng tên gọi chính xác (tên cách cục, số hiệu điều) không ra vì chỉ tìm theo nghĩa; cách viết câu hỏi lệch cách viết nguồn (giản/phồn, Hán-Việt/chữ Hán, từ thông dụng/từ luật).
**Hướng sửa:** kết hợp tìm theo nghĩa với tìm theo từ khóa (BM25); bảng thuật ngữ đồng nghĩa để mở rộng câu hỏi; chuẩn hóa chữ viết ở cả nguồn và câu hỏi; thêm bước xếp hạng lại; với nguồn có dẫn chiếu, lấy thêm đơn vị được dẫn chiếu.

## L4 — Ngữ cảnh đưa cho AI
**Cần kiểm:** AI có đọc đủ để hiểu, hay phải đoán.
**Cách đo:** ghi lại đúng nội dung hệ thống gửi cho AI ở 3–5 câu hỏi kiểm bằng một script riêng trong `_ra-soat/` gọi (import) hàm tìm kiếm / ghép ngữ cảnh của hệ thống rồi in ra tệp — không thêm dòng ghi nhật ký, không sửa cấu hình. Không gọi riêng được thì ghi "Chưa kiểm được" cho L4. Ước lượng tổng token của nguồn chuẩn từ tệp nguồn sau trích xuất (`thong_ke_doan.py` cho số thô; muốn chính xác dùng chức năng đếm token của API Anthropic).
**Dấu hiệu lỗi:** AI nhận vài mảnh rời từ nhiều chỗ; trả lời đúng một nửa điều kiện; AI "bổ sung" điều kiện nguồn không có.
**Hướng sửa (thử A/B ở Bước 4, sau khi anh duyệt chi phí và mô hình):** trả về cả đơn vị cha; nạp nguyên chương / nguyên văn bản; nếu nguồn dưới khoảng 150.000 token thì cân nhắc nạp toàn bộ và dùng bộ nhớ đệm prompt (prompt caching — phần nguồn gửi lặp lại được tính giá rẻ hơn) để giảm chi phí; gắn nhãn ngữ cảnh cho từng mảnh.

## L5 — Quy tắc và tính toán
**Cần kiểm:** phần tính cứng và bảng quy tắc khớp với nguồn chuẩn.
**Cách đo:** lập bảng quy tắc · nơi trong mã/bảng tra · căn cứ; quy tắc không có căn cứ là phát hiện. Lấy các ví dụ có lời giải ngay trong nguồn chạy qua hệ thống, so từng ô. Thử ca ranh giới của lĩnh vực.
- Căn cứ của từng quy tắc phải ghi đúng loại: **nguồn nói thẳng** (có trang/điều, đã soi ảnh hoặc bản gốc) hay **quy ước dự án** (nguồn không bàn, dự án tự chốt). Cờ "suy ra" không nói rõ là loại nào là phát hiện; soi trang trước khi kết luận nguồn có nói hay không.
- Đếm số ví dụ "tốt" và "xấu" trong bộ ca kiểm. Nguồn thường in ít ví dụ âm (bất cát, vi phạm). Khi đó biến các câu "không dùng được / không được" của nguồn (danh sách cặp cấm, câu nguyên tắc) thành **ca kiểm do máy dựng**: đầu vào thật (ngày giờ thật, hồ sơ thật), chỉ phạm đúng luật đang kiểm (mọi điều kiện khác đạt), để riêng với bộ ví dụ nguồn in và ghi rõ "máy dựng từ câu chữ, trang …". Thử làm hỏng luật để chứng minh ca bắt được (SKILL.md, nguyên tắc "Phép đo phải biết hỏng").
- Kiểm một câu của nguồn ở **mọi chỗ nó áp dụng**, không chỉ chỗ hệ thống đang dùng: dễ lộ mâu thuẫn ngay trong sách lõi hoặc văn bản (câu chữ trái với ví dụ của chính nó). Lập bảng nội dung · trang · nguồn nói gì · hệ thống đang theo bên nào để anh chọn; lựa chọn được khóa bằng một ca kiểm có ghi lý do, để lần sau không bị "sửa" nhầm.
- **Cặp quy tắc trái nhau cùng áp** (hệ thống trích mỗi câu nguồn thành một quy tắc độc lập): viết script quét mọi đầu vào có thể (mọi bàn, mọi ngày giờ trong một khoảng, mọi tổ hợp hồ sơ), tìm cặp quy tắc cho kết luận ngược nhau (một câu "được", câu khác "không được") cùng thỏa trên một đầu vào; liệt kê từng cặp kèm số đầu vào cùng áp, và xem đầu ra có cảnh báo khi cả hai cùng hiện không. Đây là chỉ số chính thay "lọt top-k" cho hệ thống quy tắc cứng (SKILL.md Bước 3).
- **Đo bằng máy mọi cách đọc trước khi hỏi duyệt:** mỗi cách đọc một câu nguồn đưa anh chọn phải kèm số đầu vào còn áp sau khi đổi, và báo câu nào thành **"không bao giờ áp"** (câu chết). Đọc đúng mặt chữ vẫn có thể ra câu chết vì cấu trúc dữ liệu cố định.
- **Thử làm hỏng chạy song song:** test quét toàn bộ đầu vào mà giữ nguyên mọi đối tượng kết quả thì tốn bộ nhớ; chạy nhiều bản song song sẽ ra test hỏng giả ngay trên bản gốc. Bản gốc chưa sửa mà có test hỏng: kiểm bộ nhớ, chạy tuần tự trước khi kết luận; test chỉ nên giữ phần tóm tắt cần so.

**Dấu hiệu lỗi:** kết quả lệch ví dụ trong nguồn; quy tắc từ nguồn phụ đè lên nguồn chuẩn mà không ghi chú; bộ ca kiểm lệch hẳn về ca tốt (vài ca xấu trên hàng chục ca tốt); căn cứ ghi "suy ra" mà không ai soi trang; hai kết luận trái nhau cùng hiện trên một đầu vào mà không có cảnh báo hay thứ tự ưu tiên.
**Hướng sửa:** biến mỗi ví dụ trong nguồn thành một ca kiểm tự động, chạy lại sau mỗi lần sửa; ghi căn cứ cạnh mỗi quy tắc trong mã; thêm bộ ca âm máy dựng như trên. Đổi chữ căn cứ trong dữ liệu quy tắc thì sinh lại mọi tệp dẫn xuất in chữ đó (báo cáo mẫu, sổ tay). Cặp quy tắc trái nhau thường có gốc là **"mảnh rời ở mức quy tắc"**: nguồn nói câu sau để làm rõ, giới hạn hay tổng kết câu trước, nhưng hệ thống tách thành hai quy tắc ngang hàng. Không vá ngay bằng cảnh báo: **đọc rộng** (cả mục, lời chú, phần lý thuyết, **ví dụ có lời giải của tác giả**) trước khi đề xuất luật chung, vì luật chung đề xuất vội dễ bị chính ví dụ của nguồn bác. Hai cách xếp thường gặp: *ưu tiên* (câu loại trừ / câu chủ / câu tổng kết / câu cấm thắng; câu thua ghi "không áp" kèm lý do và trang) hoặc *kết hợp* (giữ cả hai, thêm lời kết hợp kèm trang). Mỗi cặp phải có tên trạng thái, không để cặp "chờ sửa"; script đếm cặp chạy lại mỗi khi thêm quy tắc.

## L6 — Đầu ra và dẫn nguồn
**Cần kiểm:** người dùng biết kết luận nào do nguồn nói, kết luận nào do AI suy ra.
**Cần kiểm thêm:** hệ thống gọi mô hình nào, của ai, điều khoản dùng dữ liệu ra sao — mô hình miễn phí hoặc chưa rõ điều khoản mà nhận hồ sơ thật là phát hiện mức Cao.
**Cách đo:** với câu trả lời của bộ câu hỏi kiểm: có căn cứ; căn cứ có thật (mở đúng trang/điều đối chiếu); căn cứ hiển thị đúng quy ước của lĩnh vực; mâu thuẫn được nêu và xử lý đúng thứ bậc nguồn; câu "nguồn không trả lời" được trả lời đúng là không có căn cứ.
- Hệ thống có **khâu chặn đầu ra AI** (AI viết lời bình sau kết luận cứng, có hàm kiểm trước khi hiện): thử khâu chặn bằng **câu bẫy gọi thẳng hàm kiểm**, không gọi AI, không tốn tiền: trang bịa đổi cách viết ("trang 999", "tr 999", "p. 9", "Điều 999"); viết đúng mã luật nhưng nói ngược kết luận (mã Đạt viết "phạm", mã Loại viết "dùng được"); hứa hẹn né cụm cấm ("sẽ phát tài"); phủ định giả ("Không ai nghi ngờ… chắc chắn"); yếu tố ngoài dữ liệu; trích nguyên văn bịa. Đếm số câu lọt; thêm vài câu đúng để đếm chặn nhầm.
- Văn soạn sẵn có dẫn trang: soát bằng **ảnh trang gốc**, không qua ghi chú hay bản dịch. Số đoạn ít (dưới khoảng 50) thì soát đủ, không lấy mẫu. Sách in tờ đôi hoặc ý vắt trang: một ý có thể bắt đầu ở trang trước (thuật ngữ ở trang trước, vế kết luận ở đầu trang sau) — xem cả trang liền trước trước khi ghi "Khớp".

**Dấu hiệu lỗi:** dẫn sai trang/điều; dẫn nguồn phụ khi nguồn chuẩn nói khác; trả lời tự tin cho câu không có căn cứ; khâu chặn chỉ soát chữ (mã luật, một dạng viết số trang, cụm cấm) nên AI viết đúng mã mà nói ngược kết luận vẫn lọt; trang dẫn thiếu trang liền trước.
**Hướng sửa:** buộc mỗi kết luận kèm mã mảnh/căn cứ; tách phần "Nguồn nói" và "Diễn giải"; không tìm thấy căn cứ thì nói rõ là không có. Khâu chặn: soát **chiều kết luận theo từng mã** (lấy chiều từ kết quả của bộ chấm, so với từ phủ định/khẳng định trong cùng vế câu), bắt **mọi cách viết số trang** và chỉ cho trang có trong dữ liệu gửi AI, mở rộng cụm hứa hẹn; giữ các câu bẫy thành ca kiểm tự động.
