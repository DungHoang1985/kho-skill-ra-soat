# Định dạng thẻ, rà soát sức khỏe kho, công cụ kho, đóng dự án

Tệp tham chiếu của kỹ năng quan-ly-kho-tri-thuc (CHUNG-KN-01), đọc khi cần mẫu thẻ hồ sơ, rà soát sức khỏe kho, chạy `kho.py` hoặc đóng dự án. Nội dung chuyển nguyên văn từ SKILL.md 1.17.0 mục 9–12 (PĐX-2026-073); số mục giữ như cũ.

## 9. Định dạng thẻ hồ sơ

```yaml
---
the_ho_so:
  ma: PLDA-TT-01
  ten: "Tên đầy đủ có dấu"
  phien_ban: "1.1.2"
  trang_thai: "đã khóa"        # đang soạn · đã khóa · phát hành
  ban_goc: "Kho — D:\\CLAUDE\\…"   # hoặc "Bản chụp — gốc tại …"
  cap_nhat: "2026-10-10"
  nguoi_duyet: "Dũng · PĐX-2026-001"
  van_ban_dan_chieu:
    - ten: "Luật Đầu tư số 143/2025"
      ngay_kiem_tra: "chưa kiểm tra"
  ghi_chu: "…"
---
```

MUC-LUC (một tệp ở gốc kho: phần Dùng chung, mỗi hồ sơ một phần, bảng văn bản pháp luật dẫn chiếu) và mục lục thư viện (`van-ban-phap-luat/MUC-LUC-THU-VIEN.md`) sinh từ các thẻ; không sửa tay.

Ghi chú văn bản trong thư viện `van-ban-phap-luat\` dùng **thẻ văn bản** YAML phẳng theo 00-QUY-CHE mục 14 (`so_hieu`, `ten`, `tinh_trang`, `nhom`, `chu_de_chinh`…), không dùng thẻ hồ sơ.

## 10. Rà soát sức khỏe kho

Khi người dùng nói "Mở kho: rà soát sức khỏe kho" (cả kho hoặc một hồ sơ). Đây là thao tác rà soát trong mô hình LLM Wiki: chỉ đọc và báo cáo; có việc cần sửa thì gộp vào một phiếu.

Chạy `kiem-tra` trước: máy kiểm các mục 1, 2, 5, 6, 7 và phiếu, kỹ năng đã cài, thẻ văn bản và bản dẫn xuất của thư viện. Claude đọc để kiểm phần máy không kiểm được (mục 3, 4, 8, 9). Kiểm tra:

1. Thẻ hồ sơ khớp MUC-LUC; đường dẫn trong MUC-LUC trỏ tới tệp có thật.
2. Tệp hoặc thư mục không có trong MUC-LUC (không tính `RAW\`, `.obsidian\`).
3. Mâu thuẫn giữa các tài liệu, nhất là giữa `quyet-dinh-va-ly-do.md` và nội dung tài liệu.
4. Liên kết `[[…]]` hoặc đường dẫn gãy; tài liệu không được tài liệu nào dẫn tới.
5. Văn bản pháp luật dẫn chiếu "chưa kiểm tra" hoặc kiểm tra đã quá một tháng.
6. Gói trong `RAW\antigravity\` chưa có phiếu nhập.
7. Bản dẫn xuất (gói cài, Artifact) lệch phiên bản với bản gốc.
8. Bí mật trong quy tắc cho phép của Claude Code: ở chính kho và mỗi thư mục dự án có Git mà kho dẫn chiếu tới (ví dụ D:\he-thong-phap-ly-bds), tìm mọi `.claude\settings*.json`, kể cả trong thư mục con. Kiểm: `settings.local.json` không bị Git theo dõi (`git ls-files`); `.gitignore` của kho Git có dòng `**/.claude/settings.local.json`; danh sách `allow` và lịch sử Git của các tệp này (`git log -p --all -- "*settings*.json"`) không chứa password, token, key, `Bearer`, `://tên:mật-khẩu@`, `sk-ant-`, `ghp_`, `AIza`. Thấy bí mật: báo người dùng tự đổi khóa; không chép bí mật vào báo cáo, phiếu hay nhật ký; xóa quy tắc, `git rm --cached` và viết lại lịch sử Git chỉ làm khi người dùng duyệt.
9. Lời dặn lỗi thời trong kỹ năng và CLAUDE.md, AGENTS.md (phạm vi như điểm 8; không tính file bàn giao, NHAT-KY, phiếu vì đó là bản ghi theo thời điểm): (a) lời dặn tuyệt đối không nêu phạm vi ("không bao giờ…", "luôn…"): đề xuất viết thành phạm vi cụ thể ("hỏi trước khi…"); (b) dòng "đã đối chiếu với mã tại mốc Git …": so mốc đó với `git log` hiện tại của dự án, chỉ tính commit đụng tệp mà kỹ năng mô tả; (c) cảnh báo, lỗi hay giới hạn đã xử lý xong mà vẫn còn lời dặn. Chỉ báo, không sửa; mỗi dòng ghi tệp, câu nguyên văn ngắn, vì sao lỗi thời, câu đề xuất thay.

Báo cáo dạng bảng: vấn đề · tệp · mức độ · đề xuất xử lý.

## 11. Công cụ kho (`scripts/kho.py`)

Công cụ Python đi kèm kỹ năng, chỉ dùng thư viện chuẩn. Chạy trong không gian làm việc của Claude, trên **bản chép** của kho; công cụ không ghi vào kho, mọi tệp sinh ra đặt ở thư mục `--ra`; ghi vào kho vẫn theo phiếu. Đường dẫn công cụ: thư mục của kỹ năng đã cài, hoặc chép `_chung\ky-nang\quan-ly-kho-tri-thuc\scripts\kho.py` từ kho về.

**Claude Code trên máy:** lệnh chỉ đọc (`kiem-tra`, `so-sanh`) chạy thẳng với `--root D:\CLAUDE`; lệnh sinh tệp (`muc-luc`, `thu-vien`, `dong-goi`) đặt `--ra` ra thư mục tạm ngoài kho, rồi chép kết quả vào kho theo phiếu. Chạy bằng `python -I -X utf8` để đọc đúng tiếng Việt. Không cần dựng bản chép; phần dưới dành cho Claude trên web.

**Dựng bản chép (Claude trên web):** xóa bản chép cũ trong không gian làm việc (tệp đã xóa trên máy vẫn còn ở bản chép cũ), xem danh sách tệp kho bằng `device_list_dir`, rồi chép toàn bộ về (`device_stage_files`, tối đa 50 tệp một lần). Trong `RAW\` chỉ cần các `GHI-CHU.md` và `00-BAN-GIAO.md` của mỗi gói. Trước khi sửa, giữ một bản sao của bản chép làm "trạng thái trước phiếu".

**Trước mỗi lần chạy `muc-luc`** (và trước khi lập phiếu có dòng MUC-LUC sinh lại): xem lại `_nhat-ky\` và `_cho-duyet\` trên máy bằng `device_list_dir`. Có phiếu mới hơn lúc dựng bản chép (chat khác vừa thực hiện phiếu) → dựng lại bản chép rồi mới chạy. Bản chép cũ làm `muc-luc` đề xuất "lùi" các dòng phiếu khác vừa đổi (bài học PĐX-2026-026).

| Lệnh | Dùng khi | Ví dụ |
|---|---|---|
| `kiem-tra` | Mở phiên, rà soát sức khỏe, sau khi thực hiện phiếu | `python3 kho.py kiem-tra --root BAN-CHEP --ban-cai THU-MUC-KY-NANG-DA-CAI` (nhiều nơi: lặp `--ban-cai` hoặc nối bằng `;`) |
| `muc-luc` | Sinh lại MUC-LUC từ thẻ (giữ các cột ghi tay) | `python3 kho.py muc-luc --root BAN-CHEP --ra RA` |
| `dong-goi` | Kỹ năng đổi, cần gói mới | `python3 kho.py dong-goi --root BAN-CHEP --ra RA` |
| `so-sanh` | Bước so khác biệt sau phiếu | `python3 kho.py so-sanh --truoc TRUOC --sau SAU --trong-phieu a,b/,c` |
| `thu-vien` | Sinh lại mục lục thư viện (`van-ban-phap-luat/MUC-LUC-THU-VIEN.md`) và trang chủ đề từ thẻ văn bản | `python3 kho.py thu-vien --root BAN-CHEP --ra RA` |

`kiem-tra` báo ba mức: LỖI (phải xử lý qua phiếu), CẢNH BÁO (xem xét), THÔNG TIN. Thẻ rút gọn (`loai_the: "rút gọn"`, 00-QUY-CHE mục 14) thiếu tình trạng hoặc ngày kiểm tra chỉ báo THÔNG TIN. Mọi thẻ văn bản (đầy đủ và rút gọn) được kiểm mã theo quy tắc K1 (00-QUY-CHE mục 14): thiếu `doc_id`, `doc_id` khác mã tính từ số hiệu, loại, địa giới (cho phép hậu tố `-2`, `-3` khi trùng), thư mục khác thư mục theo số hiệu, hoặc hai thẻ trùng `doc_id` đều báo LỖI. Thư mục văn bản có tệp gốc `original.*` không phải `.doc`, `.docx`, `.md`, hoặc tệp kèm không phải `.md`, `.yaml` (ví dụ PDF, ảnh) báo LỖI, trừ hai tệp PDF ngoại lệ ghi trong 00-QUY-CHE mục 14. Tệp `.yaml` trong thư mục văn bản chỉ là `sua-doi.yaml` hoặc `hieu-luc-rieng.yaml`; `hieu-luc-rieng.yaml` được kiểm dạng theo 00-QUY-CHE mục 14 (dạng chặt: mọi giá trị trong ngoặc kép; đủ sáu trường, không trường lạ; ngày YYYY-MM-DD; ngày hiệu lực trống thì có `dieu_kien`; ngày hết sau ngày hiệu lực; nút đúng dạng mã nút, thuộc chính văn bản, không trùng; có `nguoi_duyet`, `so_phieu`) — sai báo LỖI. Mã nút có thật trong kho ngữ liệu không kiểm ở đây (kho không giữ kho ngữ liệu): cổng của hệ thống pháp lý kiểm (B2). `thu-vien` ghi hai tệp này trong mục lục thư viện với nhãn «bảng sửa đổi», «hiệu lực riêng». `so-sanh` mặc định bỏ qua `.obsidian\` (Obsidian và người dùng sửa tự do). `--truoc` là tệp sao lưu `.zip` thì so trong phạm vi tệp sao lưu: các tệp có trong tệp nén, cộng mọi tệp nằm dưới thư mục được nén nguyên thư mục (tệp mới trong đó hiện ở THÊM); thư mục chỉ nén vài tệp lẻ (ví dụ `_cho-duyet\`) không kéo theo tệp khác. Tệp nén không ghi mục thư mục (nén từng tệp): tệp cùng thư mục mà không có trong tệp nén, sửa lần cuối trước lúc tạo tệp nén, coi là có sẵn, ngoài phạm vi; tệp mới hơn tệp nén hiện ở THÊM. Tệp chuyển chỗ giữ thời điểm sửa cũ (ví dụ phiếu sang `_nhat-ky\`) thì khai ở `--pham-vi`. Thêm `--pham-vi` cho tệp mới ngoài phạm vi đó (ví dụ thư mục mới tạo). Kỹ năng ghi "Không đóng gói" ở dòng phiên bản của SKILL.md (không làm gói .zip cho claude.ai, chỉ dùng trong Claude Code qua junction) thì `kiem-tra`, `dong-goi` không đòi gói; có junction trong bản cài là đúng, không báo; chữ này phải khớp cột Cài đặt của MUC-LUC. Văn bản thư viện quá 30 ngày chưa kiểm hiệu lực gộp thành một dòng THÔNG TIN: việc rà hiệu lực thuộc dự án hệ thống pháp lý (QD-KHO-28); văn bản mà bảng "Văn bản pháp luật dẫn chiếu" của MUC-LUC ghi cho hồ sơ khác PLDA (hiện NĐ 30/2020/NĐ-CP, hồ sơ VBHC) vẫn báo CẢNH BÁO riêng. Phiên không chạy được Python: làm tay theo các mục trên.

## 12. Đóng dự án

Khi người dùng nói "đóng dự án [tên]" (ví dụ "đóng dự án sổ tay"):

1. Đối chiếu bản cuối ở nơi làm việc (Claude Doc, file bàn giao, thư mục dự án) với bản chụp trong kho; liệt kê tài liệu có bản mới hơn.
2. Lập **một phiếu gộp**: đưa bản cuối vào kho; chuyển trạng thái tài liệu (đang soạn → đã khóa hoặc phát hành, nơi đặt bản gốc chuyển về kho); chép file bàn giao cuối vào `3-ban-giao\`; ghi vào NHAT-KY là dự án đã đóng.
3. Phiên bản tiếp theo của tài liệu mở ở dự án mới; dự án mới đọc kho trực tiếp.
