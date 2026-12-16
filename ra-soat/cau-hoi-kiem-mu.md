# Nhờ Duet kiểm mù: kho skill dùng chung có nên tinh gọn không?

(Anh Dũng dán nguyên đoạn dưới cho Duet. Đoạn này cố ý KHÔNG kèm đề xuất của Thủy Còi hay kết luận của Codex.)

---

Tôi có một kho skill dùng chung cho Claude Code (12 skill, tiếng Việt, cài ở ~/.claude/skills nên nạp ở mọi dự án; vài skill chỉ dùng ở dự án pháp lý). Phần mô tả (frontmatter `description`) của mọi skill nằm trong ngữ cảnh ở mỗi lần gọi Claude; thân SKILL.md chỉ nạp khi skill được dùng.

Số đo ngày 16/12/2026 (ký tự mô tả · số dòng thân · byte cả tệp):

| skill | mô tả | dòng | byte |
|---|---|---|---|
| ap-dung-so-tay-phap-ly | 1009 | 101 | 8643 |
| ra-soat-he-thong-tri-thuc | 937 | 138 | 14358 |
| gui-lo-batch | 783 | 113 | 11469 |
| quan-ly-kho-tri-thuc | 646 | 123 | 12292 |
| phan-bien-tai-lieu-tu-duy | 479 | 77 | 6578 |
| viet-chuong-tu-duy | 456 | 50 | 6233 |
| lap-pdx-skill | 408 | 55 | 3095 |
| soan-thao-van-ban-hanh-chinh | 382 | 912 | 55725 |
| (cùng thư mục còn orchestration, orca-cli, orca-computer-use do Orca cấp, không thuộc kho) | | | |

Tham khảo bên ngoài: bộ skill công khai https://github.com/mattpocock/skills (MIT).

Hãy tự đánh giá độc lập, không cần biết người khác đề xuất gì:
1. Kho này có nên thay đổi gì để bớt token mà không làm Claude gọi skill kém đúng lúc hơn không? Nếu có, việc nào đáng làm nhất, việc nào không đáng?
2. Có rủi ro nào khi rút ngắn mô tả hoặc tách thân skill dài thành tệp tham chiếu?
3. Kết luận: ĐÁNG LÀM / LÀM MỘT PHẦN / KHÔNG ĐÁNG, kèm lý do ngắn.
