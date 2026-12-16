"""Bước 6 (0 USD): các chốt thêm sau phản biện 27/11/2026. Thư mục việc không được nằm trong kỹ năng; tệp kèm chỉ ảnh hoặc PDF;
việc bị loại đã mất tiền không tự gửi lại; hai tiến trình không cùng chạy một việc; lệnh trong SKILL.md nạp được thư viện;
tệp key hỏng không bị gửi đi, không bị in ra. Mỗi phép kiểm có ca đối chứng."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng
sys.path.insert(0, str(Path(__file__).parent))
from chung import GOC, KEY_GIA, LO, ApiLoGia, batDau, chay_lo, doc_jsonl, tao_de_bai  # noqa: E402


def main():
    K = batDau("G5-6", "Kiem buoc 6 - cac chot them sau phan bien")
    api = ApiLoGia()
    pr = None
    try:
        # a) thư mục việc trong kỹ năng bị từ chối (không ghi gì); đối chứng: cùng mẫu chép ra ngoài thì hợp lệ (bước 4a)
        mau = GOC.parent / "mau" / "tom-tat-van-ban"
        kq = [chay_lo(api, K["thu"], lenh, str(mau), *them) for lenh, them in (("kiem-de-bai", []), ("chay", ["--tran", "1"]), ("ghep", []))]
        K["ket"]("G5-6a", "Thu muc viec nam trong thu muc ky nang: kiem-de-bai, chay, ghep deu thoat 2 'ĐỀ BÀI LỖI', khong gui gi, khong ghi tep nao vao mau",
                 all(m == 2 and "nằm trong thư mục kỹ năng" in r for m, r in kq) and not api.lo and sorted(p.name for p in mau.iterdir()) == ["de-bai.json", "he-thong.md", "luoc-do.json", "viec.jsonl"],
                 f"ma: {[m for m, _ in kq]}; so lo da gui: {len(api.lo)}; tep trong mau: {sorted(p.name for p in mau.iterdir())}")

        # b) tệp kèm: .txt bị từ chối, .png và .pdf được nhận (đối chứng)
        d = tao_de_bai(K["thu"], ten="tep-kem", so_viec=2)
        for ten in ("ghi-chu.txt", "anh.png", "tai-lieu.pdf"):
            (d / ten).write_bytes(b"x")
        v = [json.loads(x) for x in (d / "viec.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        v[0]["tep"] = ["ghi-chu.txt"]
        (d / "viec.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in v), encoding="utf-8")
        m1, r1 = chay_lo(api, K["thu"], "kiem-de-bai", str(d))
        v[0]["tep"] = ["anh.png", "tai-lieu.pdf"]
        (d / "viec.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in v), encoding="utf-8")
        m2, r2 = chay_lo(api, K["thu"], "kiem-de-bai", str(d))
        K["ket"]("G5-6b", "Tep kem khong phai anh hay PDF (.txt) bi kiem-de-bai tu choi, khong bo qua lang le; .png va .pdf duoc nhan (doi chung)",
                 m1 == 2 and "không phải ảnh hay PDF" in r1 and m2 == 0, f".txt: ma {m1}; .png + .pdf: ma {m2}")

        # c) việc bị loại đã mất tiền không tự gửi lại; --gui-lai-bo-qua mới gửi lại, và chỉ gửi đúng việc đó
        d = tao_de_bai(K["thu"], ten="bi-loai", so_viec=4)
        api.che_do = {"max_tokens_ids": ["v02"]}
        y0, n0 = len(api.yeu_cau), len(api.lo)
        m3, r3 = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1")
        y1, n1 = len(api.yeu_cau), len(api.lo)
        m4, r4 = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1")  # chạy lại, chưa sửa gì
        y2, n2 = len(api.yeu_cau), len(api.lo)
        api.che_do = {}
        m5, r5 = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1", "--gui-lai-bo-qua")
        gui_lai = [y["id"] for y in api.yeu_cau[y2:]]
        K["ket"]("G5-6c", "Viec bi loai da mat tien (v02, max_tokens): chay lai khong gui lai (0 lo moi, ma 10 'con_viec_bi_bo_qua'); --gui-lai-bo-qua gui dung 1 viec v02 va xong 4/4",
                 m3 == 10 and "con_viec_bi_bo_qua" in r3 and y1 - y0 == 4 and m4 == 10 and "con_viec_bi_bo_qua" in r4 and (y2, n2) == (y1, n1)
                 and m5 == 0 and gui_lai == ["v02"] and len({x["id"] for x in doc_jsonl(d / "xong.jsonl")}) == 4,
                 f"lan 1: ma {m3}, gui {y1 - y0}; lan 2: ma {m4}, gui them {y2 - y1}, lo them {n2 - n1}; --gui-lai-bo-qua: ma {m5}, gui {gui_lai}")

        # d) hai tiến trình cùng một thư mục việc: tiến trình sau bị từ chối, không gửi gì; tiến trình đầu chết thì khóa tự nhả
        d = tao_de_bai(K["thu"], ten="hai-tien-trinh", so_viec=4)
        api.che_do = {"cho_mai": True}
        kf = K["thu"] / "Key-gia.txt"
        kf.write_text(KEY_GIA, encoding="utf-8")
        env = {**os.environ, "LO_DIA_CHI_GIA": api.url(), "LO_FILE_KEY": str(kf), "LO_SO_CHI": str(K["thu"] / "so-chi.jsonl"), "LO_CHO_GIAY": "0.2",
               "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
        y3 = len(api.yeu_cau)
        pr = subprocess.Popen([sys.executable, str(LO), "chay", str(d), "--tran", "1"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            if (d / "dang-chay.json").exists():
                break
            time.sleep(0.1)
        time.sleep(0.3)
        m6, r6 = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1")
        m6b, r6b = chay_lo(api, K["thu"], "lay-lai", str(d), "msgbatch_gia_khong_quan_trong")
        y4 = len(api.yeu_cau)
        pr.kill(); pr.wait(); pr = None
        api.che_do = {}
        m7, r7 = chay_lo(api, K["thu"], "chay", str(d), "--tran", "1")  # đối chứng: tiến trình đầu đã chết -> chạy được, đợi lô cũ
        ids = [y["id"] for y in api.yeu_cau[y3:]]
        K["ket"]("G5-6d", "Tien trinh thu hai tren cung thu muc viec (chay, lay-lai): ma 10 'dang_chay_o_tien_trinh_khac', khong gui gi; tien trinh dau chet thi chay lai duoc, 4/4 xong, khong viec nao gui hai lan",
                 m6 == 10 and "dang_chay_o_tien_trinh_khac" in r6 and m6b == 10 and "dang_chay_o_tien_trinh_khac" in r6b and y4 - y3 == 4
                 and m7 == 0 and len(ids) == len(set(ids)) == 4 and len(doc_jsonl(d / "xong.jsonl")) == 4,
                 f"tien trinh hai: chay ma {m6}, lay-lai ma {m6b}, gui them {y4 - y3 - 4}; sau khi tien trinh dau chet: ma {m7}, tong gui {len(ids)} (khac nhau {len(set(ids))})")

        # e) lệnh ghi trong SKILL.md phải nạp được thư viện anthropic với đúng các cờ python đó
        hd = (GOC.parent / "SKILL.md").read_text(encoding="utf-8")
        co = sorted(set(re.findall(r"python((?: -[\w]+(?: utf8)?)*) <kỹ năng>\\scripts\\", hd)))
        thu_co = []
        for c in co:
            r = subprocess.run([sys.executable, *c.split(), "-c", "import anthropic"], capture_output=True, text=True)
            thu_co.append((c.strip(), r.returncode))
        doi_chung = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.exit(0 if any('Roaming' in p or 'user' in p.lower() for p in sys.path) else 1)"], capture_output=True).returncode
        K["ket"]("G5-6e", "Moi bo co python ghi trong SKILL.md deu nap duoc thu vien anthropic (chay that 'import anthropic' voi dung cac co do); khong lenh nao dung -I",
                 co and all(m == 0 for _, m in thu_co) and not any("-I" in c.split() for c in co),
                 f"cac bo co trong SKILL.md: {thu_co}; (tham khao: -I co thay thu muc goi cua nguoi dung: {'co' if doi_chung == 0 else 'khong'})")

        # f) tệp key có hai dòng: coi như key lỗi, không gửi đi, không in ra; đối chứng: key một dòng có dấu xuống dòng cuối vẫn dùng được
        d = tao_de_bai(K["thu"], ten="key-hong", so_viec=2)
        da_thay = set(api.key_thay)
        m8, r8 = chay_lo(api, K["thu"], "uoc-tinh", str(d), key="khoa-bi-mat-dong-1\nkhoa-bi-mat-dong-2")
        m9, r9 = chay_lo(api, K["thu"], "uoc-tinh", str(d), key=KEY_GIA + "\n")
        K["ket"]("G5-6f", "Tep key co hai dong: ma 10 'key_loi_hoac_chua_co', API khong nhan duoc gi tu tep do, chu in ra khong chua noi dung key; key mot dong co xuong dong cuoi van dung duoc (doi chung)",
                 m8 == 10 and "key_loi_hoac_chua_co" in r8 and "khoa-bi-mat" not in r8 and not any("khoa-bi-mat" in (k or "") for k in api.key_thay - da_thay) and m9 == 0,
                 f"hai dong: ma {m8}; mot dong: ma {m9}")
    except Exception:  # noqa: BLE001
        import traceback
        K["ghi"]("LOI GIUA CHUNG: " + traceback.format_exc())
    finally:
        if pr:
            pr.kill()
        api.tat()
        K["tong"]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
