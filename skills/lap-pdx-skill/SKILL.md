---
name: lap-pdx-skill
description: Lập phiếu đề xuất (PĐX) skill dùng chung giữa các dự án Claude Code của anh Dũng. Dùng khi muốn đề xuất một skill dùng chung mới, sửa skill dùng chung có sẵn (danh sách ở D:\CLAUDE\_goi-cai-dat\skills\DANH-SACH-DONG-BO.txt), hoặc khi người dùng nói "lập PĐX skill", "đề xuất skill dùng chung", "đưa skill này vào kho". Không dùng cho phiếu PĐX của kho tri thức D:\CLAUDE (phần đó thuộc quan-ly-kho-tri-thuc).
metadata:
  version: "1.2.1"
  updated: "2026-11-27"
---

# Lập phiếu PĐX cho skill dùng chung

Phiên bản kỹ năng 1.2.1 · Mã CHUNG-KN-02 · Không đóng gói · Bản gốc: D:\CLAUDE\_chung\ky-nang\lap-pdx-skill\SKILL.md
(Không đóng gói = không làm gói .zip cho claude.ai; kỹ năng đã cài trong Claude Code qua junction cấp máy theo DANH-SACH-DONG-BO.txt.)

Bản gốc skill dùng chung nằm trong hồ sơ của kho tri thức `D:\CLAUDE` (`_chung\ky-nang\` hoặc `<hồ sơ>\2-ky-nang\`); danh sách đang đồng bộ: `D:\CLAUDE\_goi-cai-dat\skills\DANH-SACH-DONG-BO.txt`. Hộp chờ duyệt: `D:\CLAUDE\_goi-cai-dat\skills\_cho-duyet\`. Hướng dẫn đầy đủ: `D:\CLAUDE\_goi-cai-dat\skills\HUONG-DAN-SKILL-DUNG-CHUNG.md` (mục 5 và 6).

## Nguyên tắc

- Claude chỉ **lập phiếu**. Anh Dũng duyệt; skill vào hồ sơ kho bằng phiếu PĐX của kho, rồi được thêm vào danh sách đồng bộ.
- **Không** tự chép hay chuyển gì vào hồ sơ kho. **Không** sửa `DANH-SACH-DONG-BO.txt`. **Không** tạo junction. **Không** sửa thẳng skill trong kho hay qua junction ở `~/.claude/skills`, `.claude\skills`.
- Thứ tự cân nhắc trước khi lập phiếu: không cần skill → sửa skill có sẵn → tạo skill mới.

## Các bước

1. **Rà trùng** ở ba nơi: `DANH-SACH-DONG-BO.txt` (kèm các thư mục `2-ky-nang` và `_chung\ky-nang` của kho), `~/.claude/skills\`, `<dự án>\.claude\skills\`. Lập bảng bốn cột: *Skill đã có · Trùng · Mâu thuẫn · Đề xuất*.
2. **Quyết định loại**: *Tạo mới* hoặc *Sửa skill có sẵn*. Nếu skill chỉ dùng cho dự án này thì không lập phiếu; lưu ở `<dự án>\.claude\skills\<du-an>-<ten>\` với tiền tố tên dự án và ghi vào file bàn giao.
3. **Đặt tên**: chữ thường, gạch ngang, không trùng bất kỳ tên nào trong `~/.claude/skills`.
4. **Tạo thư mục phiếu**: `D:\CLAUDE\_goi-cai-dat\skills\_cho-duyet\PDX-<yyyymmdd>-<ten-skill>\` gồm `PDX.md` và `SKILL.md`.
5. **Viết `SKILL.md`** nháp với frontmatter:
   ```yaml
   ---
   name: <ten-skill>
   description: <khi nào dùng, từ khóa kích hoạt, khi nào không dùng>
   metadata:
     version: "1.0"      # sửa skill có sẵn thì tăng số
     updated: "<yyyy-mm-dd>"
   ---
   ```
   Nếu là sửa skill có sẵn: chép bản gốc trong kho (đường dẫn ở cột 2 của danh sách) rồi sửa, ghi rõ phần đổi trong `PDX.md`.
6. **Viết `PDX.md`** đúng mẫu dưới, không bỏ mục nào.
7. **Báo anh Dũng** một dòng: tên phiếu, đường dẫn, loại. Dừng ở đó.

## Mẫu `PDX.md`

```markdown
# PĐX – <ten-skill>
- Ngày: <dd/mm/yyyy>
- Dự án đề xuất: <tên + đường dẫn>
- Loại: Tạo mới / Sửa skill có sẵn
- Mục đích (1–2 câu):
- Vì sao dùng chung được:
- Rà trùng: bảng Skill đã có · Trùng · Mâu thuẫn · Đề xuất
- Phần thay đổi (nếu là sửa):
- Đã thử ở đâu, kết quả:
- Rủi ro khi áp cho dự án khác:
```
