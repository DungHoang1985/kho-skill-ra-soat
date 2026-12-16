"""G5 bước 3 (0 USD): kết quả, tiền, sổ chi. Tiền mỗi việc = token x giá x 0,5 (ghi cache 1 giờ ở việc đầu, đọc cache ở việc sau)
khớp tính tay; kết quả sai (JSON hỏng, max_tokens, lỗi, kiem.py loại) vào bo-qua.jsonl; mỗi lô một dòng sổ chi loại 'lo';
ghép ra ket-qua.jsonl + CSV; lấy lại lô cũ không tạo lô mới, không tính tiền lần hai."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng
sys.path.insert(0, str(Path(__file__).parent))
from chung import RA, ApiLoGia, batDau, chay_lo, doc_jsonl, gia, tao_de_bai  # noqa: E402

KIEM_PY = 'def kiem(du_lieu, viec):\n    if viec["id"] == "v06":\n        raise ValueError("kiem.py loai v06")\n    return du_lieu\n'


def main():
    K = batDau("G5-3", "Kiem G5 buoc 3 - ket qua, tien, so chi")
    api = ApiLoGia()
    try:
        d = tao_de_bai(K["thu"], so_viec=8, kiem_py=KIEM_PY)
        so_dir = K["thu"] / "so-chi"; so = so_dir / "so-chi.jsonl"
        api.che_do = {"sai_ids": ["v03"], "max_tokens_ids": ["v04"], "loi_ids": ["v05"]}
        ma, ra = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1", "--co-lo", "4", so_chi=so)
        xong, bo = doc_jsonl(d / "xong.jsonl"), doc_jsonl(d / "bo-qua.jsonl")
        g = gia("claude-haiku-5-5")
        chung = len((d / "he-thong.md").read_text(encoding="utf-8")) // 4
        viec = {json.loads(x)["id"]: json.loads(x) for x in (d / "viec.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}

        def tay(i):
            rieng = len(viec[i]["noi_dung"]) // 4
            cache = chung * (g[2] if i == "v01" else g[3])  # viec dau ghi cache 1 gio, sau doc cache
            return (rieng * g[0] + cache + RA * g[4]) / 1e6 * 0.5
        dung_tien = all(abs(x["usd"] - round(tay(x["id"]), 6)) < 2e-6 for x in xong)
        K["ket"]("G5-3a", "Tien moi viec = token x gia x 0,5 (v01 ghi cache 1 gio, cac viec sau doc cache) khop tinh tay; viec dat vao xong.jsonl",
                 ma == 10 and "con_viec_bi_bo_qua" in ra and sorted(x["id"] for x in xong) == ["v01", "v02", "v07", "v08"] and dung_tien,
                 f"ma {ma}; xong: {[(x['id'], x['usd']) for x in xong]}; tay v01 {tay('v01'):.6f}, v02 {tay('v02'):.6f}")

        ly_do = {x["id"]: x["ly_do"] for x in bo}
        K["ket"]("G5-3b", "Ket qua sai vao bo-qua.jsonl dung ly do: v03 JSON hong, v04 max_tokens, v05 loi (0 USD), v06 kiem.py loai; tien viec bi loai van tinh",
                 ly_do.get("v03", "").startswith("ket_qua_sai") and ly_do.get("v04") == "stop_reason=max_tokens" and ly_do.get("v05") == "errored" and "kiem.py loai v06" in ly_do.get("v06", "")
                 and next(x for x in bo if x["id"] == "v05")["usd"] == 0 and next(x for x in bo if x["id"] == "v04")["usd"] > 0,
                 f"bo qua: {ly_do}")

        dong = [x for x in doc_jsonl(so) if x.get("loai") == "lo"]
        tong_viec = sum(x["usd"] for x in xong + bo)
        K["ket"]("G5-3c", "So chi chung: moi lo mot dong loai 'lo' (2 lo), tong tien = tong tien cac viec, tienKhongGiam = tien / 0,5, du an va so viec dung",
                 len(dong) == 2 and abs(sum(x["tien"] for x in dong) - tong_viec) < 1e-5 and all(abs(x["tienKhongGiam"] - x["tien"] / 0.5) < 1e-9 for x in dong)
                 and all(x["duAn"] == str(K["thu"] / "du-an") and x["model"] == "claude-haiku-5-5" for x in dong) and [x["soViec"] for x in dong] == [4, 3],
                 f"dong so chi: {[(x['lyDo'], x['soViec'], round(x['tien'], 6)) for x in dong]}; tong viec {tong_viec:.6f}")

        n_lo, n_so = len(api.lo), len(doc_jsonl(so))
        ma_lo2 = next(x["lo"] for x in bo if x["id"] == "v06")
        (d / "kiem.py").write_text("def kiem(du_lieu, viec):\n    return du_lieu\n", encoding="utf-8")  # sua kiem.py
        m2, r2 = chay_lo(api, K["thu"], "lay-lai", str(d), ma_lo2, so_chi=so)
        xong2 = doc_jsonl(d / "xong.jsonl")
        v06 = next((x for x in xong2 if x["id"] == "v06"), {})
        K["ket"]("G5-3e", "Lay lai lo cu sau khi sua kiem.py: v06 vao xong voi 0 USD (tien da tinh), khong tao lo moi, khong them dong so chi",
                 m2 == 0 and v06.get("usd") == 0 and "lấy lại" in v06.get("ghi_chu", "") and len(api.lo) == n_lo and len(doc_jsonl(so)) == n_so,
                 f"ma {m2}; v06: {v06.get('usd')} \"{v06.get('ghi_chu', '')}\"; so lo {n_lo}->{len(api.lo)}; dong so chi {n_so}->{len(doc_jsonl(so))}")

        m3, r3 = chay_lo(api, K["thu"], "ghep", str(d), so_chi=so)
        kq = doc_jsonl(d / "ket-qua.jsonl")
        b = (d / "ket-qua.csv").read_bytes()
        dong_csv = b.decode("utf-8-sig").strip().splitlines()
        m4, r4 = chay_lo(api, K["thu"], "tinh-trang", str(d), so_chi=so)
        K["ket"]("G5-3f", "Ghep: ket-qua.jsonl (5 viec), CSV co BOM va ';' cho Excel; tinh-trang bao so viec xong va tien da chi",
                 m3 == 0 and len(kq) == 5 and b[:3] == b"\xef\xbb\xbf" and dong_csv[0] == "id;ket_qua;usd" and len(dong_csv) == 6 and "5/8 xong" in r4,
                 f"ket-qua.jsonl {len(kq)} dong; csv {len(dong_csv)} dong, dau \"{dong_csv[0]}\"; tinh trang: \"{r4.strip()}\"")
    except Exception:  # noqa: BLE001
        import traceback
        K["ghi"]("LOI GIUA CHUNG: " + traceback.format_exc())
    finally:
        api.tat()
        K["tong"]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
