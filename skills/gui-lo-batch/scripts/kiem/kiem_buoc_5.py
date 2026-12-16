"""Bước 5 (0 USD): nơi mặc định của key và sổ chi (%LOCALAPPDATA%/cong-cu-lo/) và lệnh chi-tieu.
Mỗi phép kiểm có ca đối chứng buộc phải trượt (thiếu key; khoảng ngày rỗng; ngày sai dạng; dòng sổ hỏng)."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng
sys.path.insert(0, str(Path(__file__).parent))
from chung import KEY_GIA, ApiLoGia, batDau, chay_lo, doc_jsonl, tao_de_bai  # noqa: E402


def main():
    K = batDau("G5-5", "Kiem buoc 5 - noi mac dinh cua key va so chi, lenh chi-tieu")
    api = ApiLoGia()
    try:
        d = tao_de_bai(K["thu"], so_viec=4)
        la = K["thu"] / "localappdata-gia"
        la.mkdir()
        mac_dinh = {"LO_FILE_KEY": "", "LO_SO_CHI": "", "LOCALAPPDATA": str(la)}  # bỏ hai biến ghi đè: lo.py phải tự tìm nơi mặc định

        m0, r0 = chay_lo(api, K["thu"], "uoc-tinh", str(d), them_env=mac_dinh)  # đối chứng: chưa có tệp key -> phải trượt
        (la / "cong-cu-lo").mkdir()
        (la / "cong-cu-lo" / "khoa-anthropic.txt").write_text(KEY_GIA + "-mac-dinh", encoding="utf-8")
        m1, r1 = chay_lo(api, K["thu"], "uoc-tinh", str(d), them_env=mac_dinh)
        K["ket"]("G5-5a", "Key mac dinh doc tu %LOCALAPPDATA%/cong-cu-lo/khoa-anthropic.txt: chua co tep thi ma 10 'key_loi_hoac_chua_co' (doi chung), co tep thi chay va API thay dung key do",
                 m0 == 10 and "key_loi_hoac_chua_co" in r0 and m1 == 0 and (KEY_GIA + "-mac-dinh") in api.key_thay and "sk-ant-KHONG-DUOC-DUNG" not in api.key_thay,
                 f"chua co tep: ma {m0}; co tep: ma {m1}; key API thay: {sorted(k[-12:] for k in api.key_thay if k)}")

        m2, r2 = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1", them_env=mac_dinh)
        so = la / "cong-cu-lo" / "so-chi.jsonl"
        dong = doc_jsonl(so)
        K["ket"]("G5-5b", "So chi mac dinh ghi vao %LOCALAPPDATA%/cong-cu-lo/so-chi.jsonl (1 lo, 4 viec)",
                 m2 == 0 and len(dong) == 1 and dong[0]["soViec"] == 4 and dong[0]["loai"] == "lo",
                 f"ma {m2}; so chi {so.exists()}; dong: {[(x['soViec'], round(x['tien'], 6)) for x in dong]}")

        # c) chi-tieu trên một sổ tự viết tay: số tính tay, biên ngày tính cả hai đầu, dòng hỏng bị bỏ và được đếm
        so2 = K["thu"] / "so-tay.jsonl"
        so2.write_text("\n".join([
            json.dumps({"ngay": "2026-11-01", "duAn": "A", "tien": 0.5}),
            json.dumps({"ngay": "2026-11-02", "duAn": "A", "tien": 0.25}),
            json.dumps({"ngay": "2026-11-02", "duAn": "B", "tien": 1.125}),
            json.dumps({"ngay": "2026-11-03", "duAn": "B", "tien": 2.0}),
            "{dong-hong-khong-phai-json",
            json.dumps({"ngay": "2026-11-02", "duAn": "B"}),            # thiếu tien
            json.dumps({"duAn": "B", "tien": 9.0}),                      # thiếu ngay
            json.dumps([1, 2, 3]),                                        # không phải đối tượng
        ]) + "\n", encoding="utf-8")
        _, a = chay_lo(api, K["thu"], "chi-tieu", so_chi=so2)
        _, b = chay_lo(api, K["thu"], "chi-tieu", "--tu", "2026-11-02", "--den", "2026-11-02", so_chi=so2)
        _, c = chay_lo(api, K["thu"], "chi-tieu", "--tu", "2026-11-03", so_chi=so2)
        _, e = chay_lo(api, K["thu"], "chi-tieu", "--den", "2026-11-01", so_chi=so2)
        _, rong = chay_lo(api, K["thu"], "chi-tieu", "--tu", "2999-01-01", so_chi=so2)  # đối chứng: khoảng rỗng
        K["ket"]("G5-5c", "chi-tieu tren so viet tay: tong, theo ngay, theo du an khop tinh tay; --tu/--den tinh ca hai dau; 4 dong hong bi bo va duoc dem; khoang rong ra 0",
                 "TỔNG: 3.875000 USD" in a and "4 dòng" in a and "bỏ 4 dòng hỏng" in a and "ngày 2026-11-02: 1.375000 USD" in a and "dự án A: 0.750000 USD" in a and "dự án B: 3.125000 USD" in a
                 and "TỔNG: 1.375000 USD" in b and "2 dòng" in b and "TỔNG: 2.000000 USD" in c and "1 dòng" in c and "TỔNG: 0.500000 USD" in e and "1 dòng" in e
                 and "0 dòng" in rong and "TỔNG: 0.000000 USD" in rong,
                 f"tat ca: \"{a.strip().splitlines()[-1]}\"; mot ngay: \"{b.strip().splitlines()[-1]}\"; tu 03: \"{c.strip().splitlines()[-1]}\"; den 01: \"{e.strip().splitlines()[-1]}\"")

        sai = [chay_lo(api, K["thu"], "chi-tieu", *t, so_chi=so2) for t in (["--den", "2026-11"], ["--tu", "2026-1-5"], ["--tu", "05/11/2026"], ["--tu", "2026-11-03", "--den", "2026-11-01"], ["--tu", "2026-02-30"])]
        m_vang, r_vang = chay_lo(api, K["thu"], "chi-tieu", so_chi=K["thu"] / "khong-co-so.jsonl")
        K["ket"]("G5-5d", "chi-tieu: ngay sai dang, ngay khong co that, --tu sau --den deu thoat 2 kem THAM SO LOI (khong in tong sai); so khong ton tai thi 0 dong, thoat 0",
                 all(m == 2 and "THAM SỐ LỖI" in r and "TỔNG" not in r for m, r in sai) and m_vang == 0 and "0 dòng" in r_vang,
                 f"ma cac ca sai: {[m for m, _ in sai]}; so vang: ma {m_vang}")
    except Exception:  # noqa: BLE001
        import traceback
        K["ghi"]("LOI GIUA CHUNG: " + traceback.format_exc())
    finally:
        api.tat()
        K["tong"]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
