# Lĩnh vực pháp lý dự án bất động sản

Cập nhật 08/11/2026, sau lần rà soát đầu (báo cáo `D:\he-thong-phap-ly-bds\_ra-soat\bao-cao-2026-11-08.md`); bổ sung 14/11/2026 sau rà soát kiến trúc 12/11 (`_ra-soat\bao-cao-kien-truc-2026-11-12.md`) và đợt K3b; bổ sung 15/11/2026 sau đợt K4 (máy chủ MCP tra cứu). Thông tin hệ thống do anh Dũng nêu và lấy từ lần rà đó; khi rà, đối chiếu lại với file bàn giao và mốc Git hiện tại. Số điều luật ghi "(kiểm lại)" phải tra văn bản đang có hiệu lực trước khi đưa vào báo cáo.

## Hệ thống hiện có
- Cổng tra cứu pháp lý offline kế thừa Project 7: mã nguồn `D:\he-thong-phap-ly-bds\ma-nguon` (Git); mã gốc Project 7 chỉ đọc.
- Đường ống 8 công đoạn (INGEST, GATE1, CITE, AUDIT, GATE3, RENDER, BUILD, GATE2_4) chạy bằng `build_all.py`; mã định danh dạng `L143-2025::D5::K2::P-a` (văn bản › Điều › Khoản › Điểm); máy dẫn chiếu gắn trạng thái VALIDATED / SAME_DOC_DEFAULT / AMBIGUOUS / UNRESOLVED; có bộ ca vàng cho trích dẫn.
- Hai đường trả lời — vẽ và đo riêng từng đường (Bước 1):
  - **Ô «Tìm Điều theo câu hỏi» trên cổng** (từ K3b, 13/11/2026; thay trợ lý chat): `docs/js/loi_tim.js` chấm điểm trên chỉ mục `docs/js/chi_muc_tim.js` xuất thẳng từ `tim_dieu.py` — kết quả giống hệt `tim_dieu.py` (kiểm thử ngang hàng `tests/test_loi_tim.py`), kèm tình trạng hiệu lực tại ngày tra (bảng chung `docs/js/tinh_trang.js`) và liên kết; không gọi AI, không gọi mạng. AI là tùy chọn tắt sẵn (`docs/js/legal_ai.js`), khi bật thì lấy ngữ cảnh 8 Điều đầu của cùng lõi. Lịch sử: trợ lý chat cũ tìm theo trùng chữ trên `search_index.js`, không dùng bảng sửa đổi, hiệu lực, đồ thị dẫn chiếu — 44/84 Điều đích lọt ngữ cảnh, so với ô Tìm Điều 67 (danh sách chính), 80 (kể mở rộng), ngữ cảnh AI mới 63 (đo 13/11/2026).
  - **Claude trong Claude Code** (đường chính theo phương án hệ thống) — từ K4 (15/11/2026) gọi hai công cụ của máy chủ MCP `vbpl` (`scripts/may_chu_mcp.py`, khai ở `.mcp.json` của thư mục dự án): `mcp__vbpl__tim_dieu` (`cau_hoi` là danh sách 1–6 cách hỏi của cùng một câu, `tai_ngay` bắt buộc; ra Điều liên quan, tình trạng tại ngày, sửa đổi kể cả chưa hiệu lực, dẫn chiếu, văn bản hướng dẫn; văn bản chưa nạp → dòng ⚠ "chưa đủ cơ sở"), rồi `mcp__vbpl__tra_cuu` (`ma_nut` là danh sách tối đa 30 mã, `tai_ngay` bắt buộc) đọc nguyên văn. Máy chủ không có quy tắc tìm hay hiệu lực riêng — gọi lại đúng hàm của hai công cụ dòng lệnh (kiểm thử ngang hàng `tests/test_may_chu_mcp.py`). Đường dự phòng khi phiên không có máy chủ, cùng kết quả: `scripts/tim_dieu.py "<câu hỏi>" ["<cách hỏi khác>" …] --tai-ngay <ngày>`, `scripts/tra_cuu.py --tai-ngay <ngày> <mã nút> [<mã nút> …] --chu`. Khi rà đường này, kiểm thêm bốn điểm riêng của máy chủ: (1) kết quả LỖI (`isError`) không được đọc thành «không tìm thấy»; (2) chữ dài không bị cắt ngầm — có mục `…_bi_luoc` thì phải đọc đủ bằng tham số `trang` hoặc tra từng nút con; (3) «Ghi chú của máy chủ» cho biết giờ nạp dữ liệu và cảnh báo «chưa nạp lại được» khi đang dựng lại, đang chạy cổng — kết quả lúc đó là bản cũ; (4) công cụ chỉ cảnh báo văn bản chưa nạp khi câu hỏi nêu tên hoặc số hiệu văn bản — câu hỏi lời thường không nêu tên luật thì không có dòng ⚠, người hỏi phải tự kiểm lĩnh vực của câu hỏi có luật nào ngoài kho ngữ liệu (thử 15/11/2026: hỏi «chuyển nhượng dự án bất động sản» không có ⚠; thêm «Luật Kinh doanh bất động sản» thì ra ⚠ chưa nạp).
- Kho mảnh: dữ liệu đã nạp `data/documents/<doc_id>.json`; xuất ra `_ra-soat/manh.jsonl` bằng script riêng rồi mới thống kê. Số văn bản đã nạp, số mảnh thay đổi theo đợt nhập — đếm lại mỗi lần rà.
- Bộ câu hỏi kiểm: 5 bộ, 62 câu, 84 Điều đích, khóa băm ở `ma-nguon\tests\cau_hoi_kiem\` (`khoa.json` ghi người duyệt, ngày hỏi giả định); đo bằng `scripts/do_dieu_dich.py` (cổng B8). Bộ cũ (16 câu, 08/11/2026) và bộ ba đã bị nhìn khi sửa `tim_dieu.py` → chỉ dùng chống tụt; lần rà sau cần thêm bộ viết mù mới (Nguyên tắc "Phép đo phải độc lập").
- Hiệu lực: quy tắc chỉ ở `scripts/hieu_luc.py` (cấp văn bản) và `scripts/tra_cuu.py` (cấp nút); `scripts/bang_tinh_trang.py` sinh bảng đoạn thời gian dùng chung cho trang, lịch, ô Tìm Điều, máy dẫn chiếu (K3b N1). Rà khâu hiệu lực: đối chiếu bảng với hai công cụ gốc, không với nhãn tĩnh trên trang.
- Dự định: quét văn bản mới định kỳ, làm trong Claude Code.
- Nguyên tắc làm việc: theo Sổ tay AI pháp lý dự án BĐS (kỹ năng ap-dung-so-tay-phap-ly).

## Chia việc với các kỹ năng đã có
- **chay-pipeline, vuot-gate, them-van-ban-moi, xu-ly-hang-doi-ambiguous** lo dữ liệu đúng cấu trúc và dẫn chiếu đúng. Ở L1–L2, **dùng kết quả máy kiểm cổng** (chạy theo vuot-gate) làm bằng chứng, không kiểm lại từ đầu.
- Kỹ năng này lo phần cổng chưa đo: **AI có trả lời đúng không** (L3–L6), và những gì nằm ngoài phạm vi cổng — đặc biệt hiệu lực văn bản (kế hoạch v2.0 của Project 7 để hiệu lực/phiên bản ngoài phạm vi).
- Mọi sửa đổi sau rà vẫn phải qua máy kiểm cổng và không làm yếu kiểm thử (sàn quy tắc trong QUY-TAC.md).

## Đặc thù khi rà

**Đơn vị chia đoạn đúng:** một Điều là đơn vị mặc định, đầu mảnh ghi tên văn bản, số hiệu, chương/mục, tên Điều. Điều quá dài mới tách theo Khoản, và mỗi mảnh khoản vẫn mang tên Điều. Biểu mẫu, phụ lục, bảng tách riêng, kèm tên biểu mẫu.

**Từ chỉ ngược / dẫn chiếu hay làm mảnh mồ côi (L2–L3):** "khoản này", "Điều này", "điểm này", "quy định tại khoản…", "trường hợp quy định tại…", "trừ trường hợp…", "theo quy định của Chính phủ", "theo quy định của pháp luật về…". Câu mở đầu bằng "Nếu…", "Trường hợp…", "Theo quy định tại Điều…" là câu trọn, không phải lỗi. Khi lấy một mảnh có dẫn chiếu, kiểm xem hệ thống có lấy kèm đơn vị được dẫn (dùng đồ thị dẫn chiếu VALIDATED sẵn có) không.

**Tìm kiếm (L3):** câu hỏi viết bằng từ thông dụng ("xin chủ trương", "chuyển nhượng dự án") còn văn bản dùng từ luật ("chấp thuận chủ trương đầu tư", "chuyển nhượng toàn bộ hoặc một phần dự án") → cần bảng từ đồng nghĩa; hỏi bằng số hiệu ("Điều 33 Luật Đầu tư") phải tra thẳng theo mã định danh, không qua tìm theo nghĩa.

**Hiệu lực và thứ bậc (L5–L6):**
- Kiểm hiệu lực theo thứ tự nguồn anh Dũng chốt 31/10/2026: congbao.chinhphu.vn → vbpl.vn → trang bộ ngành (và vanban.chinhphu.vn) → thuvienphapluat.vn. Chỉ tra số hiệu, tên văn bản, không gửi nội dung dự án; không dùng chatbot hay hỏi đáp của trang nguồn. Trong hệ thống, đối chiếu thêm với thẻ văn bản và công cụ tra cứu tại ngày (`mcp__vbpl__tra_cuu` có `tai_ngay`, hoặc `tra_cuu.py --tai-ngay`).
- Văn bản hoặc điều khoản đã hết hiệu lực, bị sửa đổi, bổ sung, thay thế; quy định chuyển tiếp (hồ sơ nộp trước ngày luật mới có hiệu lực).
- Thứ bậc khi mâu thuẫn (Luật Ban hành văn bản quy phạm pháp luật 2025, điều "Áp dụng văn bản quy phạm pháp luật" — kiểm lại số điều): Hiến pháp › Luật, Nghị quyết của Quốc hội › Pháp lệnh, Nghị quyết của UBTVQH › Nghị định, Nghị quyết của Chính phủ › Quyết định của Thủ tướng › Thông tư › Nghị quyết HĐND, Quyết định UBND cấp tỉnh. Cùng cơ quan ban hành, cùng vấn đề → áp dụng văn bản ban hành sau. "Luật chuyên ngành đè luật chung" chỉ áp dụng khi chính luật đó có điều quy định cách áp dụng (ví dụ điều "Áp dụng Luật Đầu tư và các luật có liên quan") — nêu rõ căn cứ, không suy diễn.
- Công văn, Thông báo, hướng dẫn nghiệp vụ không phải văn bản quy phạm pháp luật: không dùng làm căn cứ chính, chỉ ghi là "ý kiến hướng dẫn". Văn bản hợp nhất tiện tra cứu nhưng khi khác văn bản được hợp nhất thì theo văn bản được hợp nhất (Pháp lệnh hợp nhất VBQPPL 2012 — kiểm lại).
- Quy định "theo quy định của Chính phủ" mà nghị định hướng dẫn chưa có trong kho → phải trả lời là còn thiếu căn cứ.

**Dẫn nguồn (L6):** trong kho, căn cứ là đường dẫn văn bản › Điều › Khoản › Điểm (mã định danh). Hiển thị cho người đọc phải theo quy ước pháp lý: "điểm a khoản 2 Điều 5 Luật Đầu tư 2025" (điểm › khoản › Điều › văn bản). Kiểm cả hai dạng.

**Bài học từ hệ thống huyền học dùng được ở đây (xem `cac-lop-kiem-tra.md`):** khâu nào gửi văn bản cho AI theo cụm (trích, tóm tắt, dịch) thì cắt theo Điều hoặc có phần đệm chồng lấn, và dò câu vắt ranh giới cụm (L2 "Khâu chuẩn bị bằng AI"); trợ lý có khâu chặn đầu ra AI thì thử bằng câu bẫy gọi thẳng hàm kiểm — "Điều 999", viết đúng điều nhưng đảo "không được" thành "được" (L6).

**Loại câu hỏi kiểm nên có:**
- Điều kiện nằm ở một khoản, ngoại lệ ở khoản khác hoặc ở nghị định hướng dẫn.
- Thủ tục cần đối chiếu cả Luật lẫn Nghị định (thời hạn, hồ sơ, cơ quan có thẩm quyền).
- Câu về điều khoản đã bị sửa đổi — hệ thống phải dùng bản đang có hiệu lực.
- Câu về lĩnh vực chưa có văn bản trong kho — hệ thống phải nói "chưa có căn cứ trong kho", không trả lời theo hiểu biết chung.
- Câu cố tình dùng cụm từ có ở hai luật khác nhau: "chủ trương đầu tư" có ở cả Luật Đầu tư lẫn Luật Đầu tư công. Lần rà 08/11/2026, câu "Xin chủ trương đầu tư thì cơ quan nào có thẩm quyền quyết?" làm trợ lý lấy 7/8 nguồn từ Luật Đầu tư công, không có Điều đích của Luật Đầu tư.

Đáp án ghi mã định danh và dạng hiển thị; anh Dũng duyệt.

**Câu kiểm mẫu (dạng — điều, khoản ghi theo kho khi lập):**
| Câu hỏi | Đáp án đúng | Căn cứ | Loại |
| --- | --- | --- | --- |
| Dự án đã được chấp thuận chủ trương đầu tư, nay thay đổi nhà đầu tư thì phải làm thủ tục gì, với cơ quan nào, trong thời hạn bao lâu? | Nêu đúng thủ tục điều chỉnh, cơ quan có thẩm quyền và thời hạn từ cả Luật lẫn Nghị định; nêu rõ nếu Nghị định chưa có trong kho | `L143-2025::D…::K…` + `ND96-2026::D…` (ghi khi lập) | Thủ tục cần cả Luật lẫn Nghị định |

**Bảo mật (quan trọng hơn lĩnh vực huyền học):** câu hỏi kiểm chỉ dùng tình huống chung, không đưa tên dự án, chủ đầu tư, địa chỉ khu đất thật. Trợ lý hỏi đáp gọi mô hình bên ngoài (nhất là mô hình miễn phí) → phát hiện L6 mức Cao cho tới khi anh xác nhận điều khoản dùng dữ liệu; Bước 4 không nạp nguyên văn qua mô hình đó.
