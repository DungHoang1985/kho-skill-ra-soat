---
name: viet-chuong-tu-duy
description: 'Viết hoặc sửa một chương (hoặc Lời mở đầu) của tài liệu "Tư duy nghề nghiệp trong công tác pháp lý và phát triển dự án bất động sản" theo chuẩn chương mẫu Ch7, đề cương bản khóa và hồ sơ nền dự án H. Dùng ngay khi người dùng nói "viết đợt …", "viết Chương …", "sửa Chương … theo nhận xét", "Mở kho pháp lý dự án BĐS: viết đợt … tài liệu Tư duy", nhắc Giai đoạn 3, dự án H, các nút N1–N8, bảng Điểm chốt của chương, hoặc tiếp tục bản thảo tài liệu Tư duy.'
---

# Viết chương tài liệu Tư duy nghề nghiệp

Phiên bản kỹ năng 1.0.1 · Mã PLDA-KN-02 · Bản gốc: D:\CLAUDE\phap-ly-du-an-bds\2-ky-nang\viet-chuong-tu-duy\SKILL.md

Kỹ năng này chỉ chứa **cách làm**. Nội dung (luận điểm, ranh giới, dữ kiện dự án H) nằm ở các bản gốc dưới đây và phải đọc lại mỗi đợt, vì chúng thay đổi sau từng đợt. Không viết từ trí nhớ về đề cương.

## Bản gốc phải đọc trước khi viết

| Tài liệu | Ở đâu | Đọc để lấy |
|---|---|---|
| File bàn giao Giai đoạn 2 | Project: `tu-duy-nghe-nghiep/giai-doan-2-ban-khoa-va-ban-giao.md` | Dòng "Trạng thái" (chương nào đã viết, đã duyệt); A.5 thực tiễn đã xác nhận; A.6 đợt viết, thứ tự, quy tắc |
| Đề cương bản khóa | Claude Doc https://claude.ai/code/artifact/801bda14-7192-4608-8843-f788e45fd96a — tab "Đề cương chi tiết (bản khóa)" | Đề cương của chương đang viết (Phần D), nguyên tắc C1–C6 (Phần C), chuẩn đầu ra (Phần E), ranh giới (Phần G), kế hoạch (Phần H) |
| Hồ sơ nền dự án H | Cùng Claude Doc, tab "Hồ sơ nền dự án H (cho người viết)" | Dữ kiện đã khóa, giả định minh họa, câu hỏi phụ thuộc pháp luật, giới hạn "được kết luận / không được kết luận" của từng nút |
| Bản thảo | Claude Doc https://claude.ai/code/artifact/f578deb9-3135-4770-86b4-b1b609443e7f | Tab "Chương 7 (chương mẫu)" — chuẩn; các tab chương đã viết — để dẫn chiếu, tránh lặp |
| Chỉ dẫn dự án | Project instructions | Văn phong, phương pháp viết, giới hạn với Sổ tay AI |

Khi file bàn giao và Claude Doc khác nhau, Claude Doc là bản gốc. Dùng công cụ tài liệu (Claude Docs) để đọc và ghi; nạp hướng dẫn của công cụ đó trước khi gọi.

Nếu phiên có kết nối kho, có thể đọc bản chụp trong `D:\CLAUDE\phap-ly-du-an-bds\1-tri-thuc\tu-duy-nghe-nghiep\` để đối chiếu, nhưng **viết vào Claude Doc**, không viết vào kho.

## Chuẩn Ch7 (chuẩn cho mọi chương)

- Mở chương bằng một tình huống cụ thể và hai câu trả lời sai (một khẳng định quá mức, một dừng ở "chưa biết") hoặc hai cách nhìn sai tương ứng với luận điểm chương.
- Các mục `N.1`, `N.2`…: mỗi mục một luận điểm; mỗi luận điểm nêu vì sao người làm nghề hay nhìn sai, cách nhìn đúng hơn, ảnh hưởng tới hành động, giới hạn.
- Mục cuối trước bảng: **Trở lại dự án H** — trả lời đủ sáu câu hỏi tình huống (nhìn sai ở đâu; cách nhìn đúng bổ sung gì; nếu tiếp tục nhìn sai thì hệ quả gì; người có kinh nghiệm nhận diện bằng dấu hiệu nào; nguyên lý áp dụng sang tình huống khác và giới hạn; nên đề xuất và làm gì tiếp theo, với ai), kết thúc bằng hành động hoặc văn bản cụ thể tương xứng với mức chắc chắn.
- Cuối chương: bảng **Điểm chốt của chương** theo C6 — ba cột "Điểm chốt · Giới hạn khi áp dụng · Mục"; 6–8 dòng; mỗi dòng là một phân biệt hoặc phán đoán kèm điều kiện, không phải mệnh lệnh; không nội dung mới; bao được cột "phân biệt được" của chương trong chuẩn đầu ra; không gọi là "Điểm khóa", không kèm danh mục kiểm tra, câu hỏi bỏ túi hay câu hỏi ôn tập. Ch14: bảng đặt trước đoạn khép lại sách.
- Văn phong: câu ngắn, rõ chủ thể; tình huống trước, nguyên lý sau; nêu rõ đâu là kinh nghiệm, đâu là quy định; điều kiện pháp luật nêu ở mức nguyên lý kèm lưu ý kiểm tra văn bản hiện hành; không khẩu hiệu, không lên lớp, không tuyệt đối hóa ("luôn", "mọi", "phải" chỉ dùng cho giới hạn cứng chương đã nêu).
- Không lặp lập luận Ch7 đã trình bày (năm bước nhảy, ba nguồn bất định, ba cấp hành động…); chỉ dẫn chiếu.

## Trình tự một đợt

1. **Đọc** các bản gốc ở bảng trên; xác định đợt và chương theo A.6 của file bàn giao. Đọc lại Ch7 và các chương đã viết mà chương này dẫn chiếu tới.
2. **Đối chiếu hồ sơ nền.** Liệt kê nút dự án H chương sẽ dùng và câu hỏi riêng của chương cho nút đó (bảng "nút dùng ở nhiều chương"). Dữ kiện mới cần cho chương: ghi vào hồ sơ nền **trước khi dùng** và báo người dùng. Không vượt cột "không được kết luận".
3. **Kiểm tra pháp luật hiện hành** cho các điểm phụ thuộc pháp luật chương chạm tới (ví dụ N2, N6: Luật Đầu tư 143/2025, Nghị định 96/2026, pháp luật đất đai về tiến độ sử dụng đất, pháp luật xây dựng về điều kiện khởi công; N4: chuyển nhượng phần vốn góp; N7: pháp luật kinh doanh bất động sản và nhà ở). Dùng nguồn chính thức; ghi ngày kiểm tra. Luận điểm không phụ thuộc vào điều khoản cụ thể (C4): trong sách, điểm phụ thuộc pháp luật viết ở mức nguyên lý hoặc dạng câu hỏi cần xác minh.
4. **Viết** mỗi chương thành **một tab mới** trong tài liệu bản thảo, theo thứ tự chương; tên tab "Chương N". Viết từng mục một để người dùng theo dõi được.
5. **Tự kiểm tra** trước khi trình (đây là tự kiểm tra, không thay phản biện ở Giai đoạn 4):
   - C1–C6 của đề cương.
   - Ranh giới: phép thử ở Phần G đề cương cho mọi cặp chương liên quan (ví dụ Ch3 không dựng chuỗi phụ thuộc; Ch5 không kết luận vấn đề còn tranh luận; Ch7 không chọn phương án; từ hai cấu trúc trở lên → Ch8; bị yêu cầu nói, viết, ký điều không đúng → Ch13).
   - Chuẩn đầu ra của chương (Phần E): đọc xong người đọc phân biệt được gì, hành động khác đi thế nào.
   - Không trượt sang Sổ tay AI: không dẫn mã, số mục, tên gọi nội bộ của Sổ tay; không 5C/5V, dashboard, mã QT, bảng kiểm, thang đánh giá, cấp kiểm chứng, thứ bậc nguồn của Sổ tay.
   - Tình huống: đủ sáu câu hỏi, kết thúc ở hành động; có thừa nhận thực tiễn mà không trình bày cách làm sai như phương án (N6, N7).
6. **Trình** người dùng duyệt; sửa theo nhận xét (sửa câu chữ: effort Medium; sửa lập luận: High).
7. **Cuối đợt** (sau khi người dùng duyệt chương): cập nhật dòng "Trạng thái" và mục A.5 (thực tiễn người dùng xác nhận khi duyệt) của file bàn giao Giai đoạn 2; cập nhật hồ sơ nền nếu có dữ kiện mới. Ghi "bản chụp tài liệu Tư duy sau đợt [số]" làm điều cần lưu để kỹ năng quan-ly-kho-tri-thuc lập phiếu đưa bản chụp vào kho.

Cuối mỗi câu trả lời đề xuất việc tiếp theo kèm model và mức effort phù hợp (theo bảng A.6 của file bàn giao).
