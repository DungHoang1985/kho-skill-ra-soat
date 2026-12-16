---
the_ho_so:
  ma: PLDA-TT-16
  ten: "Playbook rà soát hợp đồng và NDA (legal.local.md)"
  phien_ban: "1.0.1"
  trang_thai: "đã khóa"
  ban_goc: "Kho — D:\\CLAUDE\\phap-ly-du-an-bds\\1-tri-thuc\\hop-dong\\legal.local.md"
  cap_nhat: "2026-10-31"
  nguoi_duyet: "Dũng · PĐX-2026-023, PĐX-2026-026, PĐX-2026-028"
  van_ban_dan_chieu: []
  ghi_chu: "Tên tệp giữ nguyên legal.local.md (tên plugin legal của Anthropic tìm); plugin không đọc được kho, nên bản dùng khi rà là bản sao trong gói kỹ năng ap-dung-so-tay-phap-ly (QD-HT-49, PĐX-2026-028). Vị trí do anh Dũng xác nhận 31/10/2026 (PĐX-2026-026). Ô [ĐỂ TRỐNG] là chủ đích: chưa có vị trí chuẩn. Đây là tài liệu công ty (00-QUY-CHE mục 12): chỉ sửa qua phiếu; không ghi tên công ty, đối tác, số liệu hợp đồng thật."
---

# Legal Playbook Configuration — Playbook rà soát hợp đồng và NDA

Tệp cấu hình cho việc rà soát hợp đồng theo PLDA-TT-15. Kỹ năng `ap-dung-so-tay-phap-ly` mang bản sao tệp này trong gói và đưa nó vào yêu cầu khi rà, kể cả khi gọi `legal:review-contract`, `legal:triage-nda`. Ngôn ngữ làm việc: tiếng Việt; hợp đồng có thể là tiếng Việt, tiếng Anh hoặc song ngữ.

**Quy tắc đọc playbook này (cho AI):**

1. Dòng `[ĐỂ TRỐNG]` nghĩa là công ty **chưa có vị trí chuẩn**. Gặp điều khoản tương ứng: xếp VÀNG, ghi "chưa có vị trí chuẩn", không tự đặt vị trí thay công ty.
2. **Khoảng chấp nhận để trống cho mọi điều khoản:** mọi lệch khỏi vị trí chuẩn đều xếp ít nhất VÀNG; chạm ngưỡng leo thang thì ĐỎ. Khi anh chấp nhận một lệch trong thực tế, ghi lại để bổ sung khoảng qua phiếu.
3. Mức trần, giới hạn, lãi suất luật định: **không ghi số sẵn**; khi rà phải đối chiếu văn bản gốc trong thư viện `D:\CLAUDE\van-ban-phap-luat\` hoặc nguồn chính thức, ghi rõ điều, khoản. Văn bản chưa có trong thư viện thì ghi "chưa đối chiếu được" và đề nghị nhập.
4. Mọi mục ĐỎ và mọi quyết định ký, chấp nhận rủi ro: chuyển cấp theo mục Escalation (Sổ tay 7.7).

## Contract Review Positions — Vị trí theo điều khoản

### Limitation of Liability — Phạt vi phạm, bồi thường thiệt hại, giới hạn trách nhiệm
- Vị trí chuẩn: **phạt vi phạm và bồi thường thiệt hại thực tế, áp dụng hai chiều**; mức phạt không vượt trần luật định (đối chiếu khi rà); loại trừ thiệt hại gián tiếp cho cả hai bên.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: chế tài chỉ áp cho một bên (công ty); trách nhiệm của công ty không giới hạn; mức phạt vượt trần luật định; ngoại lệ của giới hạn rộng tới mức vô hiệu hóa giới hạn.

### Indemnification — Bồi hoàn
- Vị trí chuẩn: **mỗi bên bồi hoàn cho phần do lỗi của mình gây ra, hai chiều** (vi phạm quyền của bên thứ ba, bị xử phạt hành chính, tai nạn lao động…); bên được bồi hoàn phải báo trước và phối hợp giải quyết khiếu nại.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: công ty bồi hoàn một chiều không giới hạn; bồi hoàn cho "mọi vi phạm"; công ty không được tham gia giải quyết khiếu nại.

### IP Ownership — Sở hữu trí tuệ
- Vị trí chuẩn: **mỗi bên giữ quyền có sẵn; quyền tài sản đối với sản phẩm giao nộp theo hợp đồng (thiết kế, quy hoạch, hồ sơ tư vấn…) thuộc công ty khi thanh toán**; đối tác bảo đảm sản phẩm không vi phạm quyền của bên thứ ba.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: đối tác giữ quyền và công ty chỉ được dùng hạn chế; công ty phải chuyển giao quyền có sẵn; cấp quyền vĩnh viễn, không thu hồi qua điều khoản "góp ý".

### Data Protection — Bảo vệ dữ liệu cá nhân
- Vị trí chuẩn: **bắt buộc có điều khoản bảo vệ dữ liệu cá nhân** khi đối tác xử lý dữ liệu cá nhân hộ công ty (khách hàng, người lao động…): mục đích xử lý, bảo mật, thông báo sự cố, xóa hoặc trả dữ liệu khi kết thúc; nội dung cụ thể đối chiếu pháp luật Việt Nam hiện hành khi rà (văn bản chưa có trong thư viện).
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: có xử lý dữ liệu cá nhân mà không có điều khoản; chuyển dữ liệu ra nước ngoài không có biện pháp bảo vệ.

### Confidentiality — Bảo mật (trong hợp đồng)
- Vị trí chuẩn: nghĩa vụ hai chiều; đủ năm ngoại lệ chuẩn (PLDA-TT-15 mục 8.4); bảo mật **3 năm** sau khi chấm dứt; bí mật kinh doanh: đến khi thông tin không còn là bí mật.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: bảo mật vô thời hạn với mọi thông tin không có lý do; thiếu ngoại lệ tự phát triển hoặc buộc tiết lộ theo pháp luật.

### Term and Termination — Thời hạn, chấm dứt
- Vị trí chuẩn: **không gia hạn tự động**; bên vi phạm có **15 ngày** khắc phục trước khi bị chấm dứt; công ty được **chấm dứt đơn phương báo trước 30 ngày**.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: gia hạn tự động không có thời hạn báo trước hợp lý; công ty không có quyền chấm dứt khi đối tác vi phạm; không có thời gian khắc phục cho công ty.

### Governing Law and Dispute Resolution — Luật áp dụng, giải quyết tranh chấp
- Vị trí chuẩn: **luật Việt Nam; thương lượng 30 ngày; không thành thì Tòa án có thẩm quyền nơi công ty đặt trụ sở chính**.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: luật nước ngoài; trọng tài (trong hoặc ngoài nước) hoặc Tòa án nơi khác; không có bước thương lượng trước.

### Language — Ngôn ngữ, bản ưu tiên (hợp đồng song ngữ)
- Vị trí chuẩn: **bản tiếng Việt ưu tiên** khi hai bản khác nhau.
- Ngưỡng leo thang: bản tiếng nước ngoài ưu tiên; hai bản giá trị ngang nhau mà khác nhau ở điều khoản trọng yếu.

### Signing Authority — Thẩm quyền ký, phê duyệt nội bộ
- Vị trí chuẩn: [ĐỂ TRỐNG — điền theo Điều lệ, quy chế nội bộ của công ty]
- Khi rà luôn kiểm: người ký của đối tác có thẩm quyền (người đại diện theo pháp luật hoặc giấy ủy quyền còn hạn, đúng phạm vi).
- Ngưỡng leo thang: người ký của đối tác không rõ thẩm quyền; hợp đồng cần phê duyệt nội bộ mà chưa có.

### Assignment — Chuyển giao hợp đồng, thay đổi kiểm soát
- Vị trí chuẩn: **đối tác chuyển giao phải được công ty đồng ý bằng văn bản; công ty được chuyển giao cho công ty liên kết hoặc bên nhận chuyển nhượng dự án** chỉ cần thông báo.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: đối tác được chuyển giao tự do mà công ty thì không; hợp đồng cản trở chuyển nhượng dự án hoặc vốn góp.

### Force Majeure — Bất khả kháng
- Vị trí chuẩn: **áp dụng hai chiều; bên gặp sự kiện báo trong 7 ngày; kéo dài quá 90 ngày thì mỗi bên được chấm dứt** không phải bồi thường.
- Khoảng chấp nhận: [ĐỂ TRỐNG]
- Ngưỡng leo thang: định nghĩa chỉ bảo vệ một bên; không có nghĩa vụ thông báo; không có quyền chấm dứt khi kéo dài.

### Payment Terms — Thanh toán
- Vị trí chuẩn: [ĐỂ TRỐNG — tùy từng hợp đồng]

### Insurance — Bảo hiểm
- Vị trí chuẩn: [ĐỂ TRỐNG]

## NDA Defaults — Mặc định cho NDA
- Song phương, trừ khi chỉ một bên tiết lộ.
- Thời hạn thỏa thuận: **2 năm**; thời hạn bảo mật sau khi kết thúc: **3 năm**; bí mật kinh doanh: **đến khi thông tin không còn là bí mật**.
- Ngoại lệ chuẩn bắt buộc đủ: đã công khai · đã biết trước · tự phát triển · nhận hợp pháp từ bên thứ ba · buộc tiết lộ theo pháp luật.
- Luật áp dụng, ngôn ngữ, giải quyết tranh chấp: như mục Contract Review Positions.
- ĐỎ ngay: không cạnh tranh, không lôi kéo nhân sự, độc quyền, cấp quyền SHTT, phạt định trước, điều khoản thương mại trong NDA; residuals không giới hạn ở trí nhớ không hỗ trợ hoặc áp cho bí mật kinh doanh.
- Mẫu NDA của công ty (để đề xuất ngược khi ĐỎ): [ĐỂ TRỐNG — chưa có, soạn sau]

## Escalation — Chuyển cấp
- Người nhận chuyển cấp: **Trưởng phòng pháp chế / pháp lý** (mọi mục ĐỎ); **Tổng Giám đốc** (quyết định ký, chấp nhận rủi ro).
- Khi nào bắt buộc: mọi mục ĐỎ; hợp đồng với cơ quan nhà nước; có yếu tố nước ngoài; tranh chấp đang có; ngưỡng giá trị: [ĐỂ TRỐNG].

## Response Templates — Mẫu trả lời
- Chưa cấu hình. Khi có mẫu công văn, thư trả lời: đặt tại `D:\CLAUDE\van-ban-hanh-chinh\` theo khung "dùng khi / không dùng khi" (CHUNG-TT-01 mục 8) và ghi đường dẫn ở đây.
