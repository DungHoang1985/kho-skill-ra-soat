"""G5 bước 4 (0 USD): đề bài mẫu chạy được theo đúng SKILL.md (kiem-de-bai -> uoc-tinh -> chay -> tinh-trang -> ghep) bằng API giả;
hướng dẫn nêu đủ và đúng các lệnh của lo.py; lời dặn mẫu đủ dài để cache (>= 512 token theo cách đếm của API giả)."""
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng
sys.path.insert(0, str(Path(__file__).parent))
from chung import GOC, ApiLoGia, batDau, chay_lo, doc_jsonl  # noqa: E402


def main():
    K = batDau("G5-4", "Kiem G5 buoc 4 - huong dan va de bai mau")
    api = ApiLoGia()
    try:
        mau = GOC.parent / "mau" / "tom-tat-van-ban"
        d = K["thu"] / "du-an-mau" / "lo" / "tom-tat-van-ban"
        shutil.copytree(mau, d)
        buoc = []
        for lenh in (["kiem-de-bai"], ["uoc-tinh"], ["chay", "--tran", "1"], ["tinh-trang"], ["ghep"]):
            ma, ra = chay_lo(api, K["thu"], lenh[0], str(d), *lenh[1:])
            buoc.append((lenh[0], ma, ra.strip().splitlines()[-1] if ra.strip() else ""))
        kq = doc_jsonl(d / "ket-qua.jsonl")
        so = [x for x in doc_jsonl(K["thu"] / "so-chi.jsonl") if x["loai"] == "lo"]
        K["ket"]("G5-4a", "De bai mau (sao ra du an thu) chay theo dung thu tu huong dan: 5 lenh deu thanh cong, 6/6 viec co ket qua, so chi co dong lo cua du an mau",
                 all(m == 0 for _, m, _ in buoc) and len(kq) == 6 and so and all(x["duAn"].endswith("du-an-mau") for x in so),
                 " | ".join(f"{t}: {m}" for t, m, _ in buoc) + f"; ket qua {len(kq)}; dong so chi {len(so)}")

        hd = (GOC.parent / "SKILL.md").read_text(encoding="utf-8")
        lo = (GOC / "lo.py").read_text(encoding="utf-8")
        lenh_hd = set(re.findall(r"lo\.py ([a-z-]+)", hd))
        lenh_lo = set(re.findall(r'"(kiem-de-bai|uoc-tinh|tinh-trang|ghep|chay|lay-lai|chi-tieu)"', lo))
        tuy_chon = all(t in hd for t in ("--tran", "--co-lo", "--chac", "CHUYEN_CLAUDE_CODE", "cham_tran_chi_tieu", "het_tin_dung", "key_loi_hoac_chua_co", "con_viec_bi_bo_qua"))
        K["ket"]("G5-4b", "SKILL.md neu dung va du cac lenh cua lo.py, cac tuy chon va ly do ma thoat 10",
                 lenh_hd == lenh_lo and tuy_chon, f"lenh trong huong dan: {sorted(lenh_hd)}; trong lo.py: {sorted(lenh_lo)}; tuy chon + ly do day du: {tuy_chon}")

        chu = (mau / "he-thong.md").read_text(encoding="utf-8")
        K["ket"]("G5-4c", "Loi dan mau du dai de cache (>= 512 token theo API gia, ~ len/4)", len(chu) // 4 >= 512, f"{len(chu)} ky tu -> {len(chu) // 4} token (uoc)")
    except Exception:  # noqa: BLE001
        import traceback
        K["ghi"]("LOI GIUA CHUNG: " + traceback.format_exc())
    finally:
        api.tat()
        K["tong"]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
