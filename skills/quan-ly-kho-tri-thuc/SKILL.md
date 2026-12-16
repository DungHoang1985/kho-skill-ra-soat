---
name: quan-ly-kho-tri-thuc
description: 'Quản lý kho tri thức D:\CLAUDE của người dùng (đồng thời là vault Obsidian) — mở phiên, đọc mục lục, lập và thực hiện phiếu đề xuất (PĐX), sao lưu, ghi nhật ký, phục hồi, nhập tri thức hoặc kỹ năng từ nguồn khác (kể cả vùng nhận RAW và gói bàn giao Antigravity), rà soát sức khỏe kho. Dùng ngay khi người dùng nói "Mở kho…", "rà kho", "rà soát sức khỏe kho", "xử lý phiếu", "Duyệt PĐX-…", "nhập … vào hồ sơ …", "nhập gói Antigravity", "đóng gói cách làm … thành kỹ năng", gọi /quan-ly-kho-tri-thuc, nhắc tới D:\CLAUDE, RAW, MUC-LUC, NHAT-KY; và khi kết thúc một phiên có làm việc với tài liệu trong kho, kể cả khi người dùng không nhắc tới kho.'
---

# Quản lý kho tri thức D:\CLAUDE

Phiên bản kỹ năng 2.1.0 · Mã CHUNG-KN-01 · Bản gốc: D:\CLAUDE\_chung\ky-nang\quan-ly-kho-tri-thuc\SKILL.md

Kho là nơi người dùng lưu tri thức và kỹ năng đã chỉnh lý. Yêu cầu gốc của người dùng: Claude **chủ động** đề xuất cập nhật, nhưng mỗi lần cập nhật phải có nhật ký, sao lưu và **được người dùng duyệt trước**. Kỹ năng này là trình tự để làm đúng yêu cầu đó. Quy tắc chi tiết nằm trong kho: `00-HUONG-DAN.md` (cách dùng), `00-QUY-CHE.md` (tên, thẻ, phiên bản, phiếu, sao lưu) và `van-ban-phap-luat\QUY-CHE-THU-VIEN.md` (thư viện văn bản). Tệp tham chiếu của kỹ năng: `references/ra-soat-va-cong-cu.md` (rà soát sức khỏe, công cụ kho, đóng dự án), `references/nhap-nguon.md` (nguồn ngoài, gói Antigravity). Khi kỹ năng và quy chế khác nhau, quy chế trong kho là căn cứ.

Bốn giới hạn cứng, không có ngoại lệ:

1. **Không ghi, sửa, xóa, di chuyển gì trong D:\CLAUDE khi phiếu chưa được duyệt.** Chỉ câu trả lời có chữ "Duyệt" gắn với số phiếu mới là duyệt; im lặng, "ok", "được" không phải duyệt.
2. **Không dùng Google Drive** cho kho dưới bất kỳ hình thức nào, kể cả khi công cụ Google Drive có sẵn.
3. **Sao lưu trước khi sửa.** Không có tệp sao lưu thì không sửa.
4. **`RAW\` chỉ đọc, chỉ thêm.** Không sửa, xóa, di chuyển, đổi tên tư liệu đã có trong `D:\CLAUDE\RAW\`, kể cả khi phiếu đã duyệt. Thêm tệp tư liệu mới (chép nguyên văn từ nguồn kiểm được, phiếu ghi nguồn và SHA-256) và thêm dòng vào bảng `NGUON.md` chỉ làm qua phiếu đã duyệt, không ghi đè tệp đã có (00-QUY-CHE mục 13). Các tệp `GHI-CHU.md` của RAW không phải tư liệu; chúng chỉ sửa qua phiếu như mọi tệp khác.

## 1. Xác định loại phiên

- **Có kết nối kho:** các công cụ thiết bị (`device_list_dir`, `device_stage_files`, `device_commit_files`, có thể có `device_bash`) có mặt và D:\CLAUDE đã được cấp quyền. Nếu chưa cấp quyền, xin quyền đúng một lần cho `D:\CLAUDE` (và thư mục nguồn nếu đang nhập từ thư mục trên máy), nêu lý do ngắn.
- **Claude Code trên máy:** có kết nối kho. Đọc, ghi bằng công cụ tệp (Read, Edit, Write, Bash); không có và không cần các công cụ `device_…`. Mở `D:\CLAUDE` làm dự án thì `CLAUDE.md` của kho đã nạp; chạy `kho.py` thẳng trên kho (`references/ra-soat-va-cong-cu.md` mục 11).
- **Không kết nối:** không có công cụ thiết bị, hoặc máy không phản hồi. Không Project nào giữ bản sao kho (00-QUY-CHE mục 1.7, QD-KHO-25): phiên này không đọc, không ghi được kho; báo người dùng mở ứng dụng Claude trên máy. Phiếu lập được thì gửi người dùng dưới dạng tệp, phiên kết nối kế tiếp đưa vào `_cho-duyet\`.

## 2. Mở phiên

Project có sổ theo dõi (ví dụ `SO-THEO-DOI.md` ở thư mục Project) thì đọc sổ trước khi mở kho.

1. Đọc `00-HUONG-DAN.md`, rồi `MUC-LUC.md` ở gốc kho (phần Dùng chung và phần của hồ sơ liên quan). Kho chỉ có một MUC-LUC; mỗi hồ sơ là một phần trong đó.
2. Kiểm tra phiếu còn tồn ở `_cho-duyet\`. Người dùng gửi kèm phiếu lập ở phiên không kết nối: đề xuất đưa vào `_cho-duyet\` (cần người dùng đồng ý trong câu duyệt).
3. Chạy `kiem-tra` của công cụ kho (mục 11), có `--ban-cai` khi phiên đọc được thư mục kỹ năng đã cài; kỹ năng nối ở nhiều nơi (cấp máy `~/.claude/skills` và cấp dự án `<dự án>/.claude/skills`, theo `_goi-cai-dat/skills/DANH-SACH-DONG-BO.txt`) thì truyền đủ các thư mục đó. Không chạy được thì kiểm tay: kho có tệp hoặc thư mục không có trong MUC-LUC, hoặc thẻ hồ sơ lệch MUC-LUC → báo, không tự sửa. Không tính `RAW\` và `.obsidian\` (00-QUY-CHE mục 13). Gói trong `RAW\antigravity\` mà đường dẫn chưa xuất hiện trong `_nhat-ky\` là gói chưa nhập.
4. Báo **một dòng**: tài liệu đang dùng · phiên bản · trạng thái · bản gốc ở đâu · số phiếu chờ duyệt · số gói RAW chưa nhập (nếu có) · số lỗi, cảnh báo của `kiem-tra` (nêu cụ thể khi có lỗi, ví dụ kỹ năng cài thiếu hoặc lệch bản kho).
5. Nạp kỹ năng của việc cần làm (ví dụ `ap-dung-so-tay-phap-ly`, `viet-chuong-tu-duy`, `phan-bien-tai-lieu-tu-duy`).

## 3. Trong phiên

Làm việc bình thường. Điều có thể phải cập nhật kho thì ghi nhận lại để rà cuối phiên; **không sửa kho giữa chừng**. Bản làm việc ngoài kho (Claude Doc, file bàn giao của đợt đang viết) sửa theo cách làm thông thường.

## 4. Đóng phiên

Tự rà sáu loại điều cần lưu; chỉ báo khi có:

1. Quyết định mới kèm lý do.
2. Thực tiễn người dùng xác nhận.
3. Sửa nội dung tài liệu đã khóa.
4. Bản chụp tài liệu đang soạn sau một đợt được duyệt.
5. Lỗi lặp lại, hoặc kết quả chạy thử một khung quy trình của Sổ tay.
6. Văn bản pháp luật dẫn chiếu thay đổi.

Có điều cần lưu → lập **một phiếu gộp** (mục 5) → dừng, chờ duyệt.

**Nhắc việc tay.** Cuối phiên có làm việc với kho, nêu đúng những việc người dùng phải tự làm và gửi sẵn tệp: kỹ năng nào cần cài lại (gói nào). Không có việc thì không nhắc.

## 5. Lập phiếu

Mã `PĐX-[năm]-[số]`, số liên tục trong năm: tra `_cho-duyet\` và `_nhat-ky\` để lấy số kế tiếp. Tên tệp `PDX-2026-NNN_tom-tat-khong-dau.md`.

Mẫu phiếu: 00-QUY-CHE mục 7 (giữ đúng các trường, kể cả hai dòng Kết quả duyệt và Thực hiện).

Yêu cầu khi soạn:

- Mỗi mục thay đổi đánh số để người dùng duyệt được từng mục ("Duyệt mục 1, 3").
- Số phiên bản mới ghi sẵn trong phiếu theo quy chế (X.Y.Z: Z câu chữ; Y nội dung; X cấu trúc, phương pháp, tư tưởng trung tâm). Sổ tay giữ cách đánh số riêng của nó.
- Nêu rõ tệp hoặc đoạn có thông tin nhạy cảm (tài liệu công ty, dữ liệu khách hàng, thông tin mật); những phần này chỉ vào kho khi người dùng xác nhận.
- Phiếu đổi một tên, mã, đường dẫn hay thuật ngữ xuất hiện ở nhiều tệp: quét trước trên bản chép (không ghi), liệt kê vào phiếu mọi chỗ xuất hiện (tệp · dòng · câu ngắn) kèm số đếm từng dạng; dạng có 0 chỗ thì xem lại biến thể (viết hoa, có dấu hay không dấu, gạch nối) trước khi lập phiếu. Chỗ không chắc có nên đổi (trích nguyên văn, NHAT-KY, phiếu cũ) đánh "cần xem" để người dùng quyết từng chỗ.
- Nội dung mới đủ dài thì soạn sẵn trong không gian làm việc và gửi kèm để người dùng xem trước.
- Gửi phiếu cho người dùng đọc nguyên văn, rồi dừng.

## 6. Thực hiện phiếu đã duyệt

Chỉ khi câu trả lời có "Duyệt" gắn với số phiếu. "Duyệt có sửa": cập nhật phiếu theo phần sửa, ghi rõ phần đã sửa; nếu phần sửa làm đổi phạm vi hoặc số phiên bản thì gửi lại phiếu để duyệt. Thứ tự cố định:

1. **Sao lưu.** Đưa toàn bộ hồ sơ bị ảnh hưởng vào không gian làm việc (`device_stage_files`, hoặc `device_bash` nếu có), nén thành `YYYY-MM-DD_HHMM_[ho-so]_truoc-PDX-YYYY-NNN.zip` (giờ địa phương của người dùng), ghi vào `_sao-luu\`. Kiểm tra tệp nén mở được và đủ số tệp. Phần bị ảnh hưởng chưa tồn tại → ghi "không có dữ liệu để sao lưu" và kết quả kiểm kê vào phiếu.
2. **Sửa** đúng và chỉ những mục đã duyệt. Sau mỗi lần ghi, đọc lại tệp từ máy và so mã băm với bản trong không gian làm việc; không dựa vào thông báo "đã ghi" (bài học PĐX-2026-002).
3. **Cập nhật** thẻ hồ sơ của tệp đã sửa (phiên bản, ngày, người duyệt kèm số phiếu), sinh lại MUC-LUC từ các thẻ bằng `muc-luc` (dòng mới cho tài liệu mới thì thêm tay vào đúng phần, rồi chạy lại `muc-luc` để kiểm); phiếu đụng thư viện văn bản thì sinh lại mục lục thư viện (`van-ban-phap-luat/MUC-LUC-THU-VIEN.md`) và trang chủ đề bằng `thu-vien`; thêm mục vào đầu NHAT-KY; ghi kết quả duyệt và thực hiện vào phiếu; chuyển phiếu sang `_nhat-ky\`.
4. **So khác biệt** giữa trạng thái mới và trạng thái trước phiếu bằng `so-sanh` (bản chép trước phiếu hoặc tệp sao lưu): mọi tệp đổi phải nằm trong phiếu (cộng MUC-LUC, NHAT-KY, phiếu). Có thay đổi ngoài phiếu → dừng, báo, phục hồi. Phiếu đổi tên theo danh sách chỗ xuất hiện (mục 5): quét lại bản chép sau khi sửa; dạng cũ chỉ còn ở những chỗ người dùng quyết giữ.
5. **Dẫn xuất:** đóng gói lại kỹ năng bị ảnh hưởng bằng `dong-goi`, ghi vào `_goi-cai-dat\`, gói cũ chuyển vào Thùng rác. **Cài lại gộp một lần:** nếu phiếu kế tiếp đã lập cũng đổi kỹ năng đó, báo người dùng chờ phiếu sau xong rồi cài một lần.

Bước nào lỗi: dừng, báo người dùng, phục hồi từ tệp vừa sao lưu, ghi sự việc vào phiếu và nhật ký. Không thử lại một thao tác có thể đã chạy một phần mà chưa kiểm tra trạng thái.

Báo kết quả một đoạn ngắn: phiếu, tệp sao lưu, các tệp đã đổi, kết quả so khác biệt, việc người dùng cần làm (cài lại kỹ năng, thay tệp trong Project, sao chép ra ngoài máy nếu là đợt lớn). Mỗi mục của phiếu ghi một trong bốn trạng thái: đã làm · bỏ qua (kèm lý do, ví dụ không được duyệt) · lỗi · chưa làm. Còn mục lỗi hoặc chưa làm thì báo "xong một phần", không báo "xong".

## 7. Phục hồi

Phục hồi về một thời điểm cũ là một thay đổi, nên đi qua phiếu: phiếu nêu tệp sao lưu dùng để phục hồi và phạm vi. Sau khi duyệt: sao lưu trạng thái hiện tại trước, rồi mới phục hồi; so khác biệt sau phục hồi với tệp sao lưu nguồn để chắc khớp.

## 8. Nhập tri thức, kỹ năng từ nguồn khác

Cú pháp người dùng thường gửi:

```
Mở kho: nhập [tri thức | kỹ năng | tri thức và kỹ năng] từ [Project này | cuộc trò chuyện này | đường dẫn | thư mục …] vào hồ sơ [ten-ho-so] (hoặc: hồ sơ mới [ten-ho-so]). Lấy: […]. Bỏ: […]. Lập phiếu, chờ tôi duyệt rồi mới ghi.
```

Biến thể: `Mở kho: đóng gói cách làm [mô tả] trong cuộc trò chuyện này thành kỹ năng [ten-ky-nang], hồ sơ [ten-ho-so]. …`

Nơi đọc được nguồn: mỗi cuộc trò chuyện chỉ đọc được chính nó và Project chứa nó. Nếu người dùng gửi lệnh nhập một Project khác từ nơi không đọc được, nói rõ phải gửi lệnh trong một cuộc trò chuyện mới của Project đó. Claude Doc hoặc trang Claude: đọc bằng công cụ tài liệu hoặc công cụ trang, kèm đường dẫn người dùng đưa. Thư mục trên máy: xin quyền cả thư mục nguồn và D:\CLAUDE. Vùng nhận `RAW\` trong kho đọc được ở mọi phiên có kết nối kho; đọc tại chỗ, phiếu và NHAT-KY ghi đường dẫn tệp RAW đã dùng.

**Nguồn ngoài** (kho mã nguồn mở, tài liệu bên ngoài; QD-KHO-23) và **gói bàn giao Antigravity** (`RAW\antigravity\…`): đọc `references/nhap-nguon.md` trước khi làm; phần đó thêm bước vào trình tự dưới đây.

Trình tự:

1. **Đọc nguồn.** Cuộc trò chuyện dài: chỉ dựa vào phần còn đầy đủ trong ngữ cảnh; phần nào không chắc thì hỏi người dùng thay vì đoán.
2. **Chỉnh lý.** Phân loại tri thức (nội dung để tra cứu, áp dụng) và kỹ năng (cách làm lặp lại được). Lấy bản cuối; bỏ nháp và phương án đã loại. Tách quyết định kèm lý do vào `1-tri-thuc\dinh-huong\quyet-dinh-va-ly-do.md` của hồ sơ, chỉ ghi lý do có trong nguồn. Dựng theo tầng (`1-tri-thuc`, `2-ky-nang`, `3-ban-giao`, `4-phat-hanh`), gắn thẻ hồ sơ cho từng tệp, đặt tên theo quy chế.
3. **Rà thông tin nhạy cảm.** Liệt kê trong phiếu; chỉ đưa vào khi người dùng xác nhận.
4. **Lập phiếu** liệt kê: thứ sẽ lấy (tệp đích, nguồn, phiên bản ban đầu), thứ bỏ và lý do, hồ sơ đích (hồ sơ mới thì kèm tiền tố mã, dòng bổ sung vào bảng hồ sơ của 00-HUONG-DAN và phần mới trong `MUC-LUC.md`; NHAT-KY vẫn riêng từng hồ sơ), kỹ năng mới (tên hợp lệ: chữ thường, số, gạch nối, tối đa 64 ký tự, không chứa "claude" hay "anthropic"; phiên bản 1.0.0; cách cài).
5. **Chờ duyệt**, rồi thực hiện theo mục 6.

## 9. Định dạng thẻ hồ sơ

Thẻ hồ sơ: 00-QUY-CHE mục 4 (bảng trường, ba trạng thái, mã tài liệu); mẫu YAML: `references/ra-soat-va-cong-cu.md` mục 9. Thẻ văn bản của thư viện (YAML phẳng): `van-ban-phap-luat\QUY-CHE-THU-VIEN.md`. MUC-LUC và mục lục thư viện sinh từ thẻ bằng `kho.py`; không sửa tay.

## 10. Rà soát sức khỏe kho

Khi người dùng nói "Mở kho: rà soát sức khỏe kho": làm theo `references/ra-soat-va-cong-cu.md` mục 10 (chỉ đọc và báo cáo; có việc cần sửa thì gộp vào một phiếu).

## 11. Công cụ kho (`scripts/kho.py`)

Lệnh `kiem-tra`, `muc-luc`, `dong-goi`, `so-sanh`, `thu-vien` và cách chạy (Claude Code chạy thẳng; Claude trên web dựng bản chép): `references/ra-soat-va-cong-cu.md` mục 11.

## 12. Đóng dự án

Khi người dùng nói "đóng dự án [tên]": `references/ra-soat-va-cong-cu.md` mục 12.
