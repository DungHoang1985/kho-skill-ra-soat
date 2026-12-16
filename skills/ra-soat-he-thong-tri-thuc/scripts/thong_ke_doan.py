"""Thống kê chất lượng chia đoạn (chunk) của một kho mảnh văn bản. CHỈ ĐỌC dữ liệu.

Cách dùng (Claude chạy, anh không cần gõ):
    python <thư mục kỹ năng>/scripts/thong_ke_doan.py <kho mảnh> [--truong text]
           [--mau 5] [--ngau-nhien 10] [--json _ra-soat/thong-ke-doan.json]

<kho mảnh> là:
  - một thư mục chứa các tệp .txt / .md, mỗi tệp là MỘT mảnh (đọc cả thư mục con), hoặc
  - một tệp .json (danh sách mảnh, hoặc đối tượng có khóa chunks/items/data/docs/documents)
    hoặc .jsonl (mỗi dòng một mảnh). Mảnh là chuỗi, hoặc đối tượng có trường văn bản
    (thử lần lượt: text, content, chunk, page_content, noi_dung; đổi bằng --truong).
  Mảnh nằm trong cơ sở dữ liệu vector hay do mã tạo lúc chạy → xuất ra .jsonl trước rồi
  trỏ script vào tệp đó. KHÔNG trỏ vào thư mục gốc dự án hay thư mục tài liệu nguyên văn.

Báo cáo gồm:
  - số mảnh có nội dung, số mảnh rỗng (loại khỏi mọi tỷ lệ);
  - phân bố độ dài (ký tự) và hai dấu hiệu cắt theo số ký tự: hệ số biến thiên thấp
    (độ lệch chuẩn chia trung bình; 0 = mọi mảnh dài bằng nhau) và nhiều mảnh đụng trần;
  - mảnh chỉ có tiêu đề / dòng bảng (đếm riêng, không tính là cắt ngang);
  - tỷ lệ mảnh kết thúc giữa câu;
  - tỷ lệ mảnh mở đầu bằng từ CHỈ NGƯỢC (其 此 "khoản này"… — dấu hiệu mạnh: mảnh thiếu
    phần trước) và bằng LIÊN TỪ (而 則 "nhưng"… — dấu hiệu yếu), báo riêng hai nhóm;
  - tổng ký tự, số chữ Hán, ước lượng token thô (muốn chính xác dùng API đếm token);
  - vài mảnh nghi cắt ngang và vài mảnh ngẫu nhiên (cố định hạt giống) để đọc bằng mắt.
"""
import argparse
import json
import random
import statistics
import sys
from pathlib import Path

# Dấu hai chấm cố ý KHÔNG có trong danh sách: mảnh kết thúc bằng "gồm:" / "如下：" là bị cắt trước danh sách.
KET_THUC = set("。！？!?；;」』）)】]}》〕〉.．…\"'”’")
# Từ chỉ ngược: mảnh mở đầu bằng các từ này gần như chắc chắn thiếu phần đứng trước.
CHI_NGUOC_HAN = ("其", "此", "如上", "如前", "如此", "前所", "上述", "以上", "該", "彼")
CHI_NGUOC_VIET = ("khoản này", "điều này", "điểm này", "trường hợp này", "các trường hợp trên",
                  "quy định trên", "nói trên", "nêu trên", "như trên", "như đã", "theo đó", "do đó",
                  "vì vậy", "trong đó")
# Liên từ: dấu hiệu yếu (câu luật, câu sách cũng có thể mở đầu hợp lệ bằng các từ này).
LIEN_TU_HAN = ("而", "則", "故", "但", "然", "即", "且", "乃", "亦", "又", "所以", "因此", "但是",
               "然而", "另外", "此外", "否則")
LIEN_TU_VIET = ("và ", "nhưng ", "tuy nhiên", "còn ", "hoặc ", "đồng thời", "ngoài ra", "mặt khác")
# Từ ghép bắt đầu bằng chữ trong danh sách nhưng KHÔNG phải chỉ ngược / liên từ.
LOAI_TRU_HAN = ("其他", "其中", "其實", "其餘", "其次", "此外", "故事", "即使", "乃至", "然後",
                "而且", "此時", "此法", "此格")
# (此法/此格 mở đầu một mục luận cách cục là bình thường trong sách thuật số.)
TRUONG_MAC_DINH = ("text", "content", "chunk", "page_content", "noi_dung")


def la_chu_han(c):
    o = ord(c)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0x20000 <= o <= 0x2EBEF or 0xF900 <= o <= 0xFAFF


def lay_van_ban(muc, truong):
    if isinstance(muc, str):
        return muc
    if isinstance(muc, dict):
        for t in ((truong,) if truong else TRUONG_MAC_DINH):
            if isinstance(muc.get(t), str):
                return muc[t]
    return None


def doc_tep(p):
    return p.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def doc_manh(duong_dan, truong):
    """Trả về (danh sách (mã, văn bản), số mục bị bỏ qua). Mã luôn duy nhất."""
    p = Path(duong_dan)
    if not p.exists():
        sys.exit(f"Không tìm thấy: {p}")
    if p.is_dir():
        tep = sorted(t for t in p.rglob("*") if t.is_file() and t.suffix.lower() in (".txt", ".md"))
        if not tep:
            sys.exit(f"Thư mục {p} không có tệp .txt hay .md nào.")
        return [(str(t.relative_to(p)), doc_tep(t)) for t in tep], 0
    noi_dung = doc_tep(p)
    if not noi_dung.strip():
        sys.exit(f"Tệp {p} rỗng.")
    try:
        if p.suffix.lower() == ".jsonl":
            ds = [json.loads(d) for d in noi_dung.splitlines() if d.strip()]
        elif p.suffix.lower() == ".json":
            ds = json.loads(noi_dung)
            if isinstance(ds, dict):
                for k in ("chunks", "items", "data", "docs", "documents"):
                    if isinstance(ds.get(k), list):
                        ds = ds[k]
                        break
                else:
                    ds = list(ds.values())
        else:
            sys.exit(f"Không nhận dạng được: {p} (cần thư mục, .json hoặc .jsonl)")
    except json.JSONDecodeError as e:
        sys.exit(f"Tệp {p} không phải JSON hợp lệ (dòng {e.lineno}): {e.msg}")
    ket_qua, bo_qua = [], 0
    for i, muc in enumerate(ds):
        vb = lay_van_ban(muc, truong)
        if vb is None:
            bo_qua += 1
            continue
        ma_goc = muc.get("id") if isinstance(muc, dict) else None
        ma = f"{i}" if ma_goc in (None, "") else f"{i}:{ma_goc}"
        ket_qua.append((ma, vb.replace("\r\n", "\n")))
    if not ket_qua:
        sys.exit("Không đọc được mảnh nào có trường văn bản — kiểm tra lại --truong.")
    return ket_qua, bo_qua


def dong_cuoi_khong_trong(s):
    for d in reversed(s.split("\n")):
        if d.strip():
            return d.strip()
    return ""


def phan_loai(s):
    """Trả về (chi_tieu_de, giua_cau, chi_nguoc, lien_tu) cho một mảnh đã strip."""
    dong_dau = s.split("\n", 1)[0].strip()
    dong_cuoi = dong_cuoi_khong_trong(s)
    # Tiêu đề một dòng ("Điều 2. Đối tượng áp dụng", "凡例"): ngắn, không có dấu kết câu
    # bên trong (dấu chấm sau số thứ tự không tính), không kết thúc bằng dấu kết câu.
    co_dau_ket_cau_ben_trong = any(c in "。！？!?；;…" for c in s[:-1])
    chi_tieu_de = (
        dong_cuoi.startswith("#") or dong_cuoi.startswith("|") or dong_cuoi.startswith("```")
        or ("\n" not in s and len(s) <= 60 and not co_dau_ket_cau_ben_trong
            and s[-1] not in KET_THUC and s[-1] not in ":：,，、")
    )
    giua_cau = (not chi_tieu_de) and (s[-1] not in KET_THUC)
    chi_nguoc = lien_tu = False
    if not (dong_dau.startswith("#") or dong_dau.startswith("|")):
        dau = s.lstrip("#>*-•·0123456789. 　\t（(「『\"'“‘")
        if not dau.startswith(LOAI_TRU_HAN):
            chi_nguoc = dau.startswith(CHI_NGUOC_HAN) or dau.lower().startswith(CHI_NGUOC_VIET)
            lien_tu = (not chi_nguoc) and (dau.startswith(LIEN_TU_HAN) or dau.lower().startswith(LIEN_TU_VIET))
    return chi_tieu_de, giua_cau, chi_nguoc, lien_tu


def phan_tich(manh):
    rong, tieu_de, giua_cau, chi_nguoc, lien_tu = [], [], [], [], []
    do_dai, tong_han, tong_ky_tu = [], 0, 0
    for ma, vb in manh:
        s = vb.strip()
        if not s:
            rong.append(ma)
            continue
        do_dai.append(len(s))
        tong_ky_tu += len(s)
        tong_han += sum(1 for c in s if la_chu_han(c))
        a, b, c, d = phan_loai(s)
        if a:
            tieu_de.append(ma)
        if b:
            giua_cau.append(ma)
        if c:
            chi_nguoc.append(ma)
        if d:
            lien_tu.append(ma)
    n = len(do_dai)
    if n == 0:
        sys.exit("Mọi mảnh đều rỗng — không có gì để thống kê.")
    tb = statistics.mean(do_dai)
    cv = (statistics.pstdev(do_dai) / tb) if (tb and n > 1) else None
    lon_nhat = max(do_dai)
    dung_tran = sum(1 for x in do_dai if x >= 0.9 * lon_nhat) / n
    khong_han = tong_ky_tu - tong_han
    return {
        "so_manh_co_noi_dung": n, "so_manh_rong": len(rong),
        "do_dai_ky_tu": {"nho_nhat": min(do_dai), "trung_vi": statistics.median(do_dai),
                         "trung_binh": round(tb, 1), "lon_nhat": lon_nhat,
                         "he_so_bien_thien": round(cv, 3) if cv is not None else None,
                         "ty_le_dung_tran": round(dung_tran, 3)},
        "ty_le_chi_tieu_de_hoac_bang": round(len(tieu_de) / n, 3),
        "ty_le_ket_thuc_giua_cau": round(len(giua_cau) / n, 3),
        "ty_le_mo_dau_tu_chi_nguoc": round(len(chi_nguoc) / n, 3),
        "ty_le_mo_dau_lien_tu": round(len(lien_tu) / n, 3),
        "tong_ky_tu": tong_ky_tu, "tong_chu_han": tong_han,
        # Thô: chữ Hán ~1–2 token/chữ; tiếng Việt có dấu ~2,5–4 ký tự/token.
        "uoc_luong_token": {"thap": int(tong_han * 1.0 + khong_han / 4),
                            "cao": int(tong_han * 2.0 + khong_han / 2.5)},
        "_rong": rong, "_tieu_de": tieu_de, "_giua_cau": giua_cau,
        "_chi_nguoc": chi_nguoc, "_lien_tu": lien_tu,
    }


def in_manh(bang, ma):
    s = bang[ma].strip().replace("\n", " ")
    print(f"[{ma}] {s}" if len(s) <= 120 else f"[{ma}] {s[:60]} … {s[-60:]}")


def main():
    ap = argparse.ArgumentParser(description="Thống kê chất lượng chia đoạn (chỉ đọc).")
    ap.add_argument("duong_dan")
    ap.add_argument("--truong", help="tên trường chứa văn bản trong JSON")
    ap.add_argument("--mau", type=int, default=5, help="số mảnh nghi cắt ngang in ra để đọc")
    ap.add_argument("--ngau-nhien", type=int, default=0, help="số mảnh ngẫu nhiên in ra để đọc")
    ap.add_argument("--json", help="ghi kết quả ra tệp JSON (nên đặt trong _ra-soat/)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # tránh vỡ chữ trên Windows

    manh, bo_qua = doc_manh(a.duong_dan, a.truong)
    kq = phan_tich(manh)
    d, n = kq["do_dai_ky_tu"], kq["so_manh_co_noi_dung"]
    print(f"Số mảnh có nội dung: {n} · mảnh rỗng: {kq['so_manh_rong']}"
          + (f" · mục không có trường văn bản (bỏ qua): {bo_qua}" if bo_qua else ""))
    print(f"Độ dài (ký tự): nhỏ nhất {d['nho_nhat']} · trung vị {d['trung_vi']} · trung bình {d['trung_binh']} · lớn nhất {d['lon_nhat']}")
    cv = d["he_so_bien_thien"]
    if cv is None:
        ket = "không tính được (chỉ 1 mảnh)"
    elif n >= 10 and cv < 0.15:
        ket = f"{cv} → mảnh dài gần như bằng nhau, NGHI cắt theo số ký tự"
    else:
        ket = f"{cv} → độ dài biến thiên bình thường"
    print(f"Hệ số biến thiên độ dài: {ket}")
    if d["ty_le_dung_tran"] > 0.5 and n >= 10:
        print(f"Mảnh dài ≥ 90% mảnh dài nhất: {d['ty_le_dung_tran']:.0%} → nhiều mảnh đụng trần, NGHI cắt theo số ký tự")
    print(f"Mảnh chỉ có tiêu đề / dòng bảng (không tính cắt ngang): {kq['ty_le_chi_tieu_de_hoac_bang']:.1%}")
    print(f"Mảnh kết thúc giữa câu: {kq['ty_le_ket_thuc_giua_cau']:.1%}")
    print(f"Mảnh mở đầu bằng từ chỉ ngược (dấu hiệu mạnh): {kq['ty_le_mo_dau_tu_chi_nguoc']:.1%}")
    print(f"Mảnh mở đầu bằng liên từ (dấu hiệu yếu): {kq['ty_le_mo_dau_lien_tu']:.1%}")
    print(f"Tổng ký tự: {kq['tong_ky_tu']} · chữ Hán: {kq['tong_chu_han']}")
    u = kq["uoc_luong_token"]
    print(f"Ước lượng token (thô, từ tổng mảnh — mảnh chồng lấn thì số này cao hơn nguồn thật): {u['thap']:,} – {u['cao']:,}")

    bang = dict(manh)
    random.seed(0)
    nghi = list(dict.fromkeys(kq["_chi_nguoc"] + kq["_giua_cau"] + kq["_lien_tu"]))
    if nghi and a.mau > 0:
        print(f"\n--- {min(a.mau, len(nghi))} mảnh nghi cắt ngang ---")
        for ma in random.sample(nghi, min(a.mau, len(nghi))):
            in_manh(bang, ma)
    if a.ngau_nhien > 0:
        co_noi_dung = [ma for ma, vb in manh if vb.strip()]
        print(f"\n--- {min(a.ngau_nhien, len(co_noi_dung))} mảnh ngẫu nhiên (hạt giống 0, lần sau ra y hệt) ---")
        for ma in random.sample(co_noi_dung, min(a.ngau_nhien, len(co_noi_dung))):
            in_manh(bang, ma)

    if a.json:
        dich = Path(a.json)
        if "_ra-soat" not in dich.parts:
            dich = Path("_ra-soat") / dich.name
            print(f"\nCảnh báo: tệp kết quả phải nằm trong _ra-soat/ — ghi vào {dich} thay vì {a.json}")
        dich.parent.mkdir(parents=True, exist_ok=True)
        out = {k: v for k, v in kq.items() if not k.startswith("_")}
        out["lenh"] = " ".join(sys.argv)
        for k in ("rong", "tieu_de", "giua_cau", "chi_nguoc", "lien_tu"):
            out["manh_" + k] = kq["_" + k]
        dich.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Đã ghi {dich}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # không hiện traceback cho người không lập trình
        sys.exit(f"Lỗi khi chạy thống kê: {type(e).__name__}: {e}")
