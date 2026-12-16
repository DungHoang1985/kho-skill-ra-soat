---
name: gui-lo-batch
description: Gửi nhiều yêu cầu cùng dạng tới Claude theo lô (Message Batches, giảm 50%, trả bằng tín dụng API) bằng công cụ lô dùng chung có trần tiền, ước tính miễn phí, cache lời dặn, ngắt rồi chạy lại vẫn tiếp tục lô cũ. Dùng khi một dự án cần trích, dịch, soát, chấm, phân loại, tóm tắt từ vài chục mục trở lên mà không ai chờ kết quả ngay; khi anh Dũng nói "gửi lô", "chạy batch", "chạy theo lô", "tận dụng tín dụng tặng", "xem chi tiêu lô"; và trước khi viết mới bất kỳ đoạn mã nào gọi Message Batches (dùng công cụ này, không viết lại). Không dùng khi có người đang chờ kết quả, khi việc cần hỏi qua lại hoặc cần AI tự gọi công cụ, khi lời dặn chưa ổn định, hay cho các công cụ lô riêng đang chạy tốt ở dự án cũ (kỳ môn, hệ thống pháp lý, Zalo lưu trữ, EA-SMC) trừ khi anh Dũng bảo chuyển.
metadata:
  version: "1.1"
  updated: "2026-12-02"
---

# Gửi theo lô bằng công cụ lô dùng chung

Phiên bản kỹ năng 1.1.0 · Mã CHUNG-KN-04 · Không đóng gói · Bản gốc: D:\CLAUDE\_chung\ky-nang\gui-lo-batch\SKILL.md
(Không đóng gói = không làm gói .zip cho claude.ai; kỹ năng cần Python và gói `anthropic` trên máy, chỉ dùng trong Claude Code qua junction cấp máy.)

Quy tắc khi nào dùng Batch nằm ở `D:\CLAUDE\_chung\tri-thuc\quy-tac-prompt-caching.md` (CHUNG-TT-02) quy tắc Q6; kỹ năng này là cách làm. Khi hai nơi khác nhau, CHUNG-TT-02 là căn cứ.

## 1. Trước khi làm: đủ bốn điều kiện mới dùng

1. Không ai chờ kết quả: đa số lô xong trong 1 giờ, tối đa 24 giờ.
2. Nhiều yêu cầu cùng dạng, từ vài chục trở lên.
3. Mỗi yêu cầu độc lập và một lượt: không vòng gọi công cụ, không hỏi lại.
4. Đầu ra kiểm được bằng máy: có lược đồ JSON hoặc `kiem.py`.

Thiếu một điều kiện thì làm trong phiên thường và nói rõ lý do với anh Dũng. Không tạo thêm việc chạy lô chỉ để tiêu tín dụng.

## 2. Nơi để key, sổ chi, bảng giá

| Thứ | Ở đâu | Ghi chú |
|---|---|---|
| Key Anthropic | `%LOCALAPPDATA%\cong-cu-lo\khoa-anthropic.txt` | Anh Dũng tự dán, một dòng. Claude không đọc, không in, không chép nội dung tệp này; chỉ kiểm tệp có hay không. Công cụ bỏ qua `ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL` của môi trường và ghi cứng địa chỉ API. |
| Sổ chi chung | `%LOCALAPPDATA%\cong-cu-lo\so-chi.jsonl` | Mỗi lô một dòng. Xem bằng lệnh `chi-tieu`. |
| Bảng giá | `scripts\bang-gia.json` trong kỹ năng | Model mới hoặc giá đổi: sửa qua phiếu PĐX; model không có trong bảng thì công cụ từ chối đề bài. |

Đây là nơi mặc định. Ba biến môi trường `LO_FILE_KEY`, `LO_SO_CHI`, `LO_DIA_CHI_GIA` đổi được nơi đọc key, nơi ghi sổ và địa chỉ API (chỉ nhận `http://127.0.0.1:<cổng>`); chúng chỉ dành cho bộ kiểm. Không đặt ba biến này khi chạy việc thật; thấy chúng có sẵn trong môi trường thì bỏ đi trước khi chạy.

Thiếu tệp key, tệp rỗng, tệp có hơn một dòng, hoặc key bị Anthropic từ chối: công cụ thoát mã 10 với `key_loi_hoac_chua_co`. Khi đó báo anh Dũng dán key vào đúng tệp trên rồi dừng; không tìm key ở nơi khác, không dùng key của dự án khác.

## 3. Chuẩn bị một việc lô

Mỗi việc lô là một thư mục `<dự án>\lo\<tên việc>\`. Mẫu: `mau\tom-tat-van-ban\` trong kỹ năng; **chép mẫu ra thư mục dự án rồi mới chạy**. Công cụ từ chối mọi thư mục việc nằm trong thư mục kỹ năng (kỹ năng nằm trong kho, không được ghi vào).

| Tệp | Nội dung |
|---|---|
| `de-bai.json` | `model` (ví dụ `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`), `effort` (`low` … `max`), `max_tokens`, `he_thong` (tên tệp lời dặn), `luoc_do` (tên tệp lược đồ JSON; bỏ trống nếu muốn trả chữ thường), `ra_du_kien` (token ra dự kiến mỗi việc), `cache` (`1h`, `5m`, `tat`), `du_an` (tùy chọn) |
| lời dặn (ví dụ `he-thong.md`) | Phần dùng chung cho mọi việc. Dài từ khoảng 512 token trở lên thì được cache: việc đầu ghi cache, các việc sau đọc lại với giá thấp |
| `viec.jsonl` | Mỗi dòng một việc: `{"id": "khong-dau-1", "noi_dung": "…"}`; thêm `"tep": ["anh.png", "tai-lieu.pdf"]` (đường dẫn tương đối) nếu cần gửi kèm tệp. Chỉ nhận ảnh và PDF; loại khác bị từ chối ở bước kiểm đề bài, phải đổi sang PDF hoặc dán chữ vào `noi_dung`. `id` chỉ gồm chữ không dấu, số, `_`, `-`, tối đa 64 ký tự, không trùng. Không xóa hay đổi `id` sau khi đã gửi lô |
| `kiem.py` (tùy chọn) | `def kiem(du_lieu, viec): …; return du_lieu`; `raise ValueError("lý do")` để loại kết quả sai (việc đó vào `bo-qua.jsonl`, tiền vẫn tính). Chỉ ném `ValueError`, `KeyError`, `TypeError`: lỗi loại khác làm công cụ dừng giữa lúc thu lô |

Model do anh Dũng chọn; chưa nói thì hỏi một câu trắc nghiệm kèm ước tính tiền của từng model. Mỗi yêu cầu chạy với `thinking` thích ứng và `effort` của đề bài. Mới thử với API thật trên `claude-haiku-5-5`; model khác thì bước thử ở mục 4.1 là lần thử đầu, model đời cũ (trước 4.6) có thể không nhận `thinking` thích ứng.

## 4. Trình tự chạy (không bỏ bước)

Đường dẫn công cụ: `scripts\lo.py` trong thư mục kỹ năng này. Chạy bằng `python -X utf8` (không thêm `-I`: gói `anthropic` cài ở thư mục gói của người dùng, `-I` làm Python không thấy nó).

1. **Thử trước ở chế độ thường.** Lấy 5–10 việc đại diện, gồm cả việc dài nhất, chạy trong phiên (không qua lô) với đúng lời dặn và lược đồ; đưa anh Dũng xem kết quả. Lời dặn chưa đạt thì sửa rồi thử lại. Chỉ gửi lô khi anh xác nhận mẫu đạt.
2. **Kiểm đề bài** (không gọi API):
   `python -X utf8 <kỹ năng>\scripts\lo.py kiem-de-bai <thư mục việc>`
3. **Ước tính** (đếm token bằng API đếm, miễn phí; đã tính giảm 50%):
   `python -X utf8 <kỹ năng>\scripts\lo.py uoc-tinh <thư mục việc>`
   Báo anh Dũng ba số: dự kiến có cache, dự kiến không cache, và mức cao khi mọi việc dùng hết `max_tokens` (công cụ gọi là "trần lý thuyết"). Đây là ước tính, xem giới hạn ở mục 8. Báo xong thì chạy tiếp, **không dừng chờ anh chốt trần** (anh Dũng quyết 02/12/2026, PĐX-2026-084).
4. **Chạy** (trần tự đặt):
   `python -X utf8 <kỹ năng>\scripts\lo.py chay <thư mục việc>`
   Không ghi `--tran` thì công cụ tự đặt trần = trần lý thuyết của cả việc × 1,2 và in dòng `Trần tự đặt: … USD`. Lô bình thường không chạm mức này; nó chỉ chặn khi chi vượt xa mức có thể (công cụ lỗi, gửi lại nhiều lần). Chỉ ghi `--tran <USD>` (cộng dồn mọi lần chạy của việc này) khi anh Dũng tự nêu một mức thấp hơn.
   Mặc định mỗi lô 20 việc, đổi bằng `--co-lo`. Lần chạy đầu của một việc mới: dùng `--co-lo 5` để lô đầu nhỏ, xem tiền thật rồi mới tăng. Thêm `--chac` để ước mỗi việc theo `max_tokens` (dè dặt hơn, gửi ít việc hơn mỗi lô). Lệnh này đợi lô xong nên chạy nền. Ngắt giữa lúc đợi rồi chạy lại thì công cụ đợi tiếp lô cũ. Mỗi thư mục việc chỉ một tiến trình chạy: tiến trình thứ hai bị từ chối.
5. **Xem tình trạng và ghép kết quả:**
   `python -X utf8 <kỹ năng>\scripts\lo.py tinh-trang <thư mục việc>`
   `python -X utf8 <kỹ năng>\scripts\lo.py ghep <thư mục việc>`
   `ghep` ghi `ket-qua.jsonl` và `ket-qua.csv` (mở được bằng Excel tiếng Việt).
6. **Kiểm kết quả rồi mới báo xong:** đếm số việc xong so với số việc gửi; đọc `bo-qua.jsonl` và nêu từng lý do; mở ngẫu nhiên vài kết quả đối chiếu với đầu vào. Báo anh Dũng: số việc đạt, số bị loại và vì sao, tiền đã chi so với trần.

Sửa `kiem.py` sau khi lô đã chạy: chấm lại kết quả cũ, không gửi lại, không tính tiền lần hai (Anthropic giữ kết quả 29 ngày). Lệnh này luôn thoát 0, kể cả khi vẫn còn việc bị loại; xem `tinh-trang` để biết:
`python -X utf8 <kỹ năng>\scripts\lo.py lay-lai <thư mục việc> <mã lô>`

Xem tổng chi theo ngày và theo dự án (thêm `--tu`, `--den` dạng YYYY-MM-DD, tính cả hai đầu):
`python -X utf8 <kỹ năng>\scripts\lo.py chi-tieu`

## 5. Mã thoát

`0`: xong. `1`: lỗi không lường trước (mất mạng khi đợi lô, mã lô sai, `kiem.py` ném lỗi lạ), có in vết lỗi; đọc lỗi rồi chạy lại, công cụ tiếp tục từ lô đang chờ. `2`: đề bài hoặc tham số lỗi (in rõ từng lỗi). `10` kèm dòng `CHUYEN_CLAUDE_CODE: <lý do>` (các lệnh `chay`, `uoc-tinh`, `lay-lai`):

| Lý do | Nghĩa | Làm gì |
|---|---|---|
| `cham_tran_chi_tieu` | Việc kế tiếp sẽ vượt trần | Với trần tự đặt, đây là dấu hiệu bất thường (chi vượt xa ước tính, gửi lại nhiều lần): dừng, tìm nguyên nhân, báo anh Dũng số đã chi và số việc còn lại; anh đồng ý thì chạy tiếp với `--tran` cao hơn. Lúc này việc bị loại chưa được báo: xem thêm `bo-qua.jsonl` |
| `het_tin_dung` | Tài khoản hết tín dụng | Báo anh; chờ cấp lại hoặc làm phần còn lại trong phiên thường nếu anh đồng ý |
| `key_loi_hoac_chua_co` | Thiếu tệp key, tệp hỏng, hoặc key bị từ chối | Báo anh dán key vào tệp ở mục 2; dừng |
| `con_viec_bi_bo_qua` | Không còn việc nào để gửi, nhưng có việc bị loại | Đọc `bo-qua.jsonl`, báo lý do. Việc bị loại mà đã mất tiền (kết quả sai, hết `max_tokens`, `kiem.py` loại) **không tự gửi lại**: sửa `kiem.py` rồi `lay-lai`, hoặc sửa lời dặn, `max_tokens` rồi chạy với `--gui-lai-bo-qua` (mất tiền lần nữa, hỏi anh trước). Việc bị loại 0 USD (lỗi máy chủ, hết hạn 24 giờ) tự gửi lại ở lần chạy sau |
| `dang_chay_o_tien_trinh_khac` | Đang có tiến trình khác chạy việc này | Không chạy thêm; đợi tiến trình kia xong |
| `khong_ro_lo_da_tao` | Mất kết nối đúng lúc tạo lô | Không chạy lại ngay. Báo anh xem danh sách lô ở Console Anthropic: lô đã có thì `lay-lai <mã lô>`, chưa có mới chạy lại |

## 6. Tệp công cụ ghi trong thư mục việc

`xong.jsonl` (việc đạt: kết quả, tiền, token), `bo-qua.jsonl` (việc bị loại và lý do), `dang-chay.json` (lô đang chờ), `dang-chay.khoa` (khóa một tiến trình), `da-xu-ly_<mã lô>.json`, `ket-qua.jsonl`, `ket-qua.csv`; có `kiem.py` thì Python tạo thêm `__pycache__`. Công cụ không ghi gì vào thư mục kỹ năng.

## 7. Kiểm công cụ

Sau mỗi lần sửa công cụ hoặc bảng giá, và khi nghi công cụ hỏng, chạy cả bộ kiểm (0 USD, API lô giả trên máy, không mở cửa sổ, nhật ký ở thư mục tạm của máy):

`python -X utf8 <kỹ năng>\scripts\kiem\chay_het.py`

Thoát 0 và in `CA BO: n/n DAT` mới là đạt. Bộ kiểm không gọi API thật: nó không chứng minh được hành vi của API thật (giá, cache trong lô, model nhận tham số nào). Bước thử ở mục 4.1 và lô đầu nhỏ ở mục 4.4 là phép kiểm với API thật.

## 8. Giới hạn đã biết của công cụ

- **Trần là trần mềm.** Công cụ dừng trước khi gửi lô mà ước tính sẽ vượt trần, nhưng tiền thật của một lô có thể cao hơn ước tính: phần riêng ước theo trung bình ba việc đầu, token suy nghĩ tính vào token ra, lời dặn ghi cache đắt hơn giá vào thường, bậc giá cao của Haiku 5.5 (trên 100.000 token) không được ước. Mức vượt tối đa khoảng một lô. `--chac` và `--co-lo` nhỏ thu hẹp mức vượt, không xóa được nó. Trần tự đặt (trần lý thuyết × 1,2) đã có khoảng đệm cho phần ước không tính được; khi anh Dũng tự nêu `--tran`, đặt thấp hơn số tiền anh chịu được một khoảng bằng một lô.
- **Khe hở khi tạo lô.** Tiến trình chết đúng giữa lúc Anthropic nhận lô và lúc công cụ ghi `dang-chay.json` thì lần chạy sau gửi lại các việc đó. Hiếm, nhưng khi thấy tiền ở Console cao hơn sổ chi thì nghĩ tới chỗ này.
- **Sổ chi có thể thiếu.** Công cụ dừng giữa lúc thu kết quả một lô (mất mạng, `kiem.py` ném lỗi lạ) thì dòng sổ chi của lô đó thiếu tiền các việc đã ghi trước lúc dừng. Số ở Console Anthropic là số đúng; đối chiếu khi cần chính xác.
- **Model trả về không có trong bảng giá** thì tiền việc đó ghi 0. Giữ bảng giá cập nhật.

## 9. Chỗ dễ vấp

- Kết quả lô trả về không theo thứ tự; công cụ đã ghép theo `id`, không tự ghép theo vị trí dòng.
- Lời dặn dưới khoảng 512 token không được cache; `uoc-tinh` báo rõ. Muốn cache thì gộp tài liệu mẫu vào lời dặn, không lặp chữ cho đủ dài.
- Việc bị loại vẫn mất tiền. Vì vậy thử mẫu trước và viết `kiem.py` chặt ngay từ đầu.
- Không gửi trong lô thứ thuộc mục Bảo mật hay dữ liệu khách hàng chưa được anh Dũng đồng ý đưa lên API.
