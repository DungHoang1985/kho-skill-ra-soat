"""G5 bước 2 (0 USD): chạy có trần. 50 việc, trần đủ cho khoảng 12 việc -> dừng đúng trước khi vượt (mã 10, chạm trần);
mỗi yêu cầu gửi lời dặn có cache_control TTL 1 giờ, effort, lược đồ JSON; hết tín dụng / key lỗi -> mã 10 đúng lý do;
ngắt giữa chừng khi lô đang chờ rồi chạy lại -> đợi lô cũ, không gửi trùng việc; --chac gửi ít hơn mỗi lô."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng
sys.path.insert(0, str(Path(__file__).parent))
from chung import LO, ApiLoGia, KEY_GIA, batDau, chay_lo, doc_jsonl, tao_de_bai  # noqa: E402


def main():
    K = batDau("G5-2", "Kiem G5 buoc 2 - chay co tran (ghi tay va tu dat)")
    api = ApiLoGia()
    try:
        d = tao_de_bai(K["thu"], so_viec=50)
        ma, ra = chay_lo(api, K["thu"], "uoc-tinh", str(d))
        u = json.loads(ra.splitlines()[0])
        e = u["moi_viec"] + u["moi_viec_ra"]  # uoc moi viec (khong tinh cache, ra du kien)
        tran = round(12.5 * e, 8)
        ma, ra = chay_lo(api, K["thu"], "chay", str(d), "--tran", str(tran), "--co-lo", "5")
        xong = doc_jsonl(d / "xong.jsonl")
        chi = sum(x["usd"] for x in xong)
        K["ket"]("G5-2a", "50 viec, tran ~12,5 viec: dung voi ma 10 'cham_tran_chi_tieu', da chi <= tran, viec ke tiep se vuot tran, chua lam het",
                 ma == 10 and "CHUYEN_CLAUDE_CODE: cham_tran_chi_tieu" in ra and chi <= tran + 1e-9 and chi + e > tran and 0 < len(xong) < 50,
                 f"tran {tran:.6f} USD (moi viec uoc {e:.6f}); xong {len(xong)} viec, da chi {chi:.6f}; ma {ma}; \"{ra.strip().splitlines()[-1]}\"")

        p = [y["params"] for y in api.yeu_cau]
        cc = [((y.get("system") or [{}])[0]).get("cache_control") for y in p]
        K["ket"]("G5-2b", "Moi yeu cau: loi dan co cache_control ttl 1h, effort low, luoc do JSON (output_config.format), thinking adaptive, dung model; lo toi da 5 viec",
                 p and all(c == {"type": "ephemeral", "ttl": "1h"} for c in cc) and all(y["output_config"].get("effort") == "low" and y["output_config"]["format"]["type"] == "json_schema" for y in p)
                 and all(y.get("thinking") == {"type": "adaptive"} and y["model"] == "claude-haiku-5-5" for y in p) and max(len(v["yc"]) for v in api.lo.values()) <= 5,
                 f"{len(p)} yeu cau trong {len(api.lo)} lo; cache_control: {cc[0]}; output_config: {json.dumps(p[0]['output_config'])[:90]}")

        # c) het tin dung, key loi
        d2 = tao_de_bai(K["thu"], ten="het-tien", so_viec=3)
        api.che_do = {"het_tien": True}
        m1, r1 = chay_lo(api, K["thu"], "chay", str(d2), "--tran", "1")
        api.che_do = {"key_sai": True}
        m2, r2 = chay_lo(api, K["thu"], "chay", str(d2), "--tran", "1")
        api.che_do = {}
        m3, r3 = chay_lo(api, K["thu"], "chay", str(d2), "--tran", "1", key="")
        K["ket"]("G5-2c", "Het tin dung -> ma 10 'het_tin_dung'; key bi tu choi / tep key rong -> ma 10 'key_loi_hoac_chua_co'; khong ghi viec xong",
                 m1 == 10 and "het_tin_dung" in r1 and m2 == 10 and "key_loi_hoac_chua_co" in r2 and m3 == 10 and "key_loi_hoac_chua_co" in r3 and not doc_jsonl(d2 / "xong.jsonl"),
                 f"het tien: {m1} \"{r1.strip().splitlines()[-1]}\"; key sai: {m2} \"{r2.strip().splitlines()[-1]}\"; key rong: {m3}")

        # d) ngat khi lo dang cho, chay lai -> doi lo cu, khong gui trung
        d3 = tao_de_bai(K["thu"], ten="ngat", so_viec=8)
        api.che_do = {"cho_mai": True}
        y0 = len(api.yeu_cau)
        kf = K["thu"] / "Key-gia.txt"; kf.write_text(KEY_GIA, encoding="utf-8")
        env = {**os.environ, "LO_DIA_CHI_GIA": api.url(), "LO_FILE_KEY": str(kf), "LO_SO_CHI": str(K["thu"] / "so-chi.jsonl"), "LO_CHO_GIAY": "0.2", "PYTHONIOENCODING": "utf-8"}
        pr = subprocess.Popen([sys.executable, str(LO), "chay", str(d3), "--tran", "1", "--co-lo", "4"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            if (d3 / "dang-chay.json").exists():
                break
            time.sleep(0.1)
        time.sleep(0.5)
        pr.kill(); pr.wait()
        con_cho = (d3 / "dang-chay.json").exists()
        api.che_do = {}
        m4, r4 = chay_lo(api, K["thu"], "chay", str(d3), "--tran", "1", "--co-lo", "4")
        ids = [y["id"] for y in api.yeu_cau[y0:]]  # moi yeu cau gui tu luc chay viec "ngat"
        xong3 = doc_jsonl(d3 / "xong.jsonl")
        K["ket"]("G5-2d", "Ngat khi lo dang cho (dang-chay.json con), chay lai: doi lo cu roi lam tiep, 8/8 viec xong, khong viec nao gui hai lan",
                 con_cho and m4 == 0 and len(xong3) == 8 and len({x["id"] for x in xong3}) == 8 and len(ids) == len(set(ids)) == 8,
                 f"sau khi ngat con dang-chay.json: {con_cho}; chay lai ma {m4}; xong {len(xong3)}; so lan gui cac viec: {len(ids)} (khac nhau {len(set(ids))})")

        # e) --chac: uoc theo max_tokens -> lo nho hon
        d4 = tao_de_bai(K["thu"], ten="chac", so_viec=20)
        n0 = len(api.lo)
        tran5 = round(6 * (u["moi_viec"] + u["moi_viec_ra_toi_da"]), 8)
        m5, r5 = chay_lo(api, K["thu"], "chay", str(d4), "--tran", str(tran5), "--chac")
        co_lo = [len(api.lo[m]["yc"]) for m in list(api.lo)[n0:]]
        chi5 = sum(x["usd"] for x in doc_jsonl(d4 / "xong.jsonl"))
        K["ket"]("G5-2e", "--chac: uoc moi viec theo max_tokens (truong hop xau nhat) -> lo dau chi 6 viec (khong --chac se la 20); tong chi khong vuot tran",
                 co_lo and co_lo[0] == 6 and chi5 <= tran5 + 1e-9, f"tran {tran5:.6f}; cac lo: {co_lo}; da chi {chi5:.6f}; ma {m5}")

        # f) khong ghi --tran: tu dat tran = tran ly thuyet x 1,2, chay het, khong vuot tran tu dat
        d5 = tao_de_bai(K["thu"], ten="tu-dat-tran", so_viec=6)
        m6a, r6a = chay_lo(api, K["thu"], "uoc-tinh", str(d5))
        tlt = json.loads(r6a.splitlines()[0])["tran_ly_thuyet"]
        m6, r6 = chay_lo(api, K["thu"], "chay", str(d5))
        xong6 = doc_jsonl(d5 / "xong.jsonl")
        chi6 = sum(x["usd"] for x in xong6)
        tu_dat = round(tlt * 1.2, 6)
        K["ket"]("G5-2f", "Khong ghi --tran: in 'Tran tu dat' = tran ly thuyet x 1,2 (tinh tay tu uoc-tinh), chay het 6/6, ma 0, da chi <= tran tu dat",
                 m6 == 0 and f"Trần tự đặt: {tu_dat} USD" in r6 and len(xong6) == 6 and chi6 <= tu_dat + 1e-9,
                 f"tran ly thuyet {tlt}; tu dat may in: {[d for d in r6.splitlines() if 'tự đặt' in d]}; tay {tu_dat}; xong {len(xong6)}; chi {chi6:.6f}; ma {m6}")
    except Exception:  # noqa: BLE001
        import traceback
        K["ghi"]("LOI GIUA CHUNG: " + traceback.format_exc())
    finally:
        api.tat()
        K["tong"]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
