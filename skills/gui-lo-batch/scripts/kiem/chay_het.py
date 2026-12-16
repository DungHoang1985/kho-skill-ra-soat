"""Chạy cả bộ kiểm công cụ lô (0 USD, API giả trên máy, không mở cửa sổ). Thoát 0 khi: đủ sáu bước, mọi phép kiểm ĐẠT,
và thư mục kỹ năng không có thêm tệp nào sau khi chạy. Nhật ký: thư mục tạm của máy (hoặc KIEM_KQ_DIR).

    python -X utf8 chay_het.py
"""
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DAY = Path(__file__).parent
KY_NANG = DAY.parents[1]
BUOC = [f"kiem_buoc_{i}.py" for i in range(1, 7)]  # ghim danh sách: thiếu một bước là không đạt


def cay():
    return sorted(str(p.relative_to(KY_NANG)) for p in KY_NANG.rglob("*"))


def main():
    truoc = cay()
    dat = tong = 0
    hong = [f for f in BUOC if not (DAY / f).is_file()]
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    for ten in BUOC:
        f = DAY / ten
        if not f.is_file():
            print(f"{ten}: THIEU TEP", flush=True)
            continue
        r = subprocess.run([sys.executable, "-X", "utf8", str(f)], capture_output=True, text=True, encoding="utf-8", env=env, timeout=900)
        ra = (r.stdout or "") + (r.stderr or "")
        for d in ra.splitlines():
            if re.match(r"^G5-\d\w+ (DAT|KHONG DAT)", d):
                print(d[:170], flush=True)
        m = re.search(r"TONG: (\d+)/(\d+) DAT", ra)
        if not m or "LOI GIUA CHUNG" in ra:
            hong.append(ten)
            print(f"{ten}: KHONG CO DONG TONG hoac loi giua chung\n{ra[-800:]}", flush=True)
            continue
        dat += int(m.group(1))
        tong += int(m.group(2))
    moi = sorted(set(cay()) - set(truoc))
    print(f"SACH {'DAT' if not moi else 'KHONG DAT'} - Bo kiem khong tao tep nao trong thu muc ky nang" + (f": {moi[:6]}" if moi else ""), flush=True)
    print(f"\nCA BO: {dat}/{tong} DAT" + (f" · buoc hong: {hong}" if hong else "") + (" · co tep moi trong ky nang" if moi else ""), flush=True)
    return 0 if tong and dat == tong and not hong and not moi else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
