#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Công cụ kho tri thức D:\\CLAUDE — đi kèm kỹ năng quan-ly-kho-tri-thuc (CHUNG-KN-01).

Claude chạy công cụ trong không gian làm việc của Claude, trên BẢN CHÉP của kho
(thư mục gốc kho đã chép về, ví dụ /mnt/user-data/uploads/CLAUDE). Công cụ không
ghi vào kho; mọi tệp sinh ra đặt ở thư mục --ra, ghi vào kho vẫn theo phiếu.

Bản chép phải ĐỦ và KHÔNG CŨ: xóa bản chép cũ rồi chép lại toàn bộ kho
(trừ tư liệu trong RAW, chỉ cần GHI-CHU.md và 00-BAN-GIAO.md của mỗi gói).

Lệnh:
  kiem-tra    rà sức khỏe kho bằng máy (thêm --ban-cai THƯ-MỤC để đối chiếu kỹ năng đã cài;
              lặp lại --ban-cai hoặc nối nhiều thư mục bằng ";" khi kỹ năng nối ở nhiều nơi,
              ví dụ ~/.claude/skills và <dự án>/.claude/skills)
  muc-luc     cập nhật MUC-LUC từ thẻ hồ sơ; ghi bản mới ra --ra, in phần khác
  dong-goi    đóng gói lại kỹ năng có bản gốc khác gói hiện có; gói mới đặt ở --ra
  so-sanh     so hai trạng thái kho (thư mục hoặc tệp sao lưu .zip với thư mục)
  thu-vien    sinh mục lục thư viện (van-ban-phap-luat/MUC-LUC-THU-VIEN.md) và trang
              chủ đề từ thẻ văn bản; ghi bản mới ra --ra, in phần khác

Kỹ năng ghi "Không đóng gói" ở dòng phiên bản của SKILL.md (không làm gói .zip cho
claude.ai, chỉ dùng trong Claude Code qua junction; PĐX-2026-075) không bị coi là thiếu
gói; có junction ở bản cài là đúng, không báo.

Chỉ dùng thư viện chuẩn của Python 3.
"""
import argparse, datetime, hashlib, io, json, os, re, shutil, sys, zipfile

# ---------------------------------------------------------------- tiện ích chung
VUNG_KHONG_HO_SO = {"RAW", ".obsidian", "_sao-luu", "_nhat-ky", "_cho-duyet", "_goi-cai-dat"}
MA_RE = r"(?:KHO-\d{2}|[A-Z]+-[A-Z]{2,3}-\d{2})"


def hom_nay():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    except Exception:
        return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).date()


def doc(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def bam(data):
    return hashlib.sha256(data).hexdigest()


def bam_tep(p):
    with open(p, "rb") as f:
        return bam(f.read())


def moi_tep(root):
    """Mọi tệp trong bản chép, đường dẫn tương đối dạng a/b/c."""
    kq = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            kq.append(os.path.relpath(os.path.join(dp, f), root).replace(os.sep, "/"))
    return sorted(kq)


def bo_ngoac(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v.replace("\\\\", "\\").replace('\\"', '"')


def doc_the(p):
    """Đọc thẻ hồ sơ (khối YAML the_ho_so ở đầu tệp). Trả về dict hoặc None."""
    try:
        t = doc(p)
    except (UnicodeDecodeError, OSError):
        return None
    if not t.startswith("---"):
        return None
    end = t.find("\n---", 3)
    if end < 0:
        return None
    head = t[3:end]
    if "the_ho_so" not in head:
        return None
    the, vbdc, trong_vb = {}, [], False
    for line in head.splitlines():
        m = re.match(r"^  (\w+):\s*(.*)$", line)
        if m:
            k, v = m.group(1), m.group(2)
            trong_vb = (k == "van_ban_dan_chieu")
            if k != "van_ban_dan_chieu":
                the[k] = bo_ngoac(v)
            continue
        if trong_vb:
            m2 = re.match(r"^\s+-\s*ten:\s*(.*)$", line)
            if m2:
                vbdc.append({"ten": bo_ngoac(m2.group(1))})
            m3 = re.match(r"^\s+ngay_kiem_tra:\s*(.*)$", line)
            if m3 and vbdc:
                vbdc[-1]["ngay_kiem_tra"] = bo_ngoac(m3.group(1))
    the["van_ban_dan_chieu"] = vbdc
    return the


def thu_muc_ky_nang(root):
    """Thư mục kỹ năng trong kho: _chung/ky-nang/* và [ho-so]/2-ky-nang/*."""
    kq = []
    for rel in moi_tep(root):
        parts = rel.split("/")
        if parts[-1] != "SKILL.md":
            continue
        if parts[0] in VUNG_KHONG_HO_SO:
            continue
        if (len(parts) == 4 and parts[0] == "_chung" and parts[1] == "ky-nang") or \
           (len(parts) == 4 and parts[1] == "2-ky-nang"):
            kq.append("/".join(parts[:-1]))
    return sorted(kq)


def thong_tin_ky_nang(root, d):
    t = doc(os.path.join(root, d, "SKILL.md"))
    ten = os.path.basename(d)
    m = re.search(r"^name:\s*['\"]?([^'\"\n]+)['\"]?\s*$", t, re.M)
    if m:
        ten = m.group(1).strip()
    m = re.search(r"Phiên bản kỹ năng ([0-9.]+) · Mã (" + MA_RE + ")", t)
    dong = next((x for x in t.splitlines() if "Phiên bản kỹ năng" in x), "")
    chua_cai = bool(re.search(r"\bKhông đóng gói\b", dong))
    return {"dir": d, "ten": ten, "phien_ban": m.group(1) if m else None, "ma": m.group(2) if m else None,
            "chua_cai": chua_cai}


def tep_ky_nang(root, d):
    """Các tệp của một kỹ năng (đường dẫn tương đối trong thư mục kỹ năng)."""
    base = os.path.join(root, d)
    kq = []
    for dp, dn, fn in os.walk(base):
        dn[:] = [x for x in dn if x != "__pycache__"]
        for f in fn:
            if f.endswith(".pyc"):
                continue
            kq.append(os.path.relpath(os.path.join(dp, f), base).replace(os.sep, "/"))
    return sorted(kq)


def tai_lieu_co_the(root):
    """{ma: (duong_dan, the)} cho mọi tệp có thẻ hồ sơ (bỏ bản sao trong references/)."""
    kq = {}
    for rel in moi_tep(root):
        if not rel.endswith(".md"):
            continue
        parts = rel.split("/")
        if parts[0] in VUNG_KHONG_HO_SO or "references" in parts:
            continue
        the = doc_the(os.path.join(root, rel))
        if the and the.get("ma"):
            kq[the["ma"]] = (rel, the)
    return kq


def tach_o(line):
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in s[1:-1].split("|")]


def ghep_o(cells):
    return "| " + " | ".join(cells) + " |"


# ---------------------------------------------------------------- MUC-LUC
def cap_nhat_muc_luc(root, ngay=None):
    """Cập nhật MUC-LUC từ thẻ hồ sơ và kỹ năng.
    Cột lấy từ thẻ: Tên, Phiên bản, Trạng thái, Cập nhật; kỹ năng: Phiên bản, tên gói.
    Cột ghi tay (Bản gốc rút gọn, ghi chú kèm, bảng bản dẫn xuất, văn bản dẫn chiếu) giữ nguyên.
    Trả về (văn bản mới, danh sách thay đổi, danh sách lỗi)."""
    p = os.path.join(root, "MUC-LUC.md")
    goc = doc(p)
    lines = goc.split("\n")
    tl = tai_lieu_co_the(root)
    kn = {}
    for d in thu_muc_ky_nang(root):
        i = thong_tin_ky_nang(root, d)
        if i["ma"]:
            kn[i["ma"]] = i
    doi, loi, thay_ma = [], [], set()
    for idx, line in enumerate(lines):
        cells = tach_o(line)
        if not cells or not re.match("^" + MA_RE + "$", cells[0]):
            continue
        ma = cells[0]
        thay_ma.add(ma)
        moi = list(cells)
        if len(cells) == 7:                      # bảng tri thức, bàn giao, dùng chung
            if ma not in tl:
                loi.append(f"{ma}: có dòng trong MUC-LUC nhưng không thấy tệp có thẻ hồ sơ mã này")
                continue
            rel, the = tl[ma]
            moi[1] = the.get("ten", cells[1])
            moi[2] = the.get("phien_ban", cells[2])
            moi[3] = the.get("trang_thai", cells[3])
            moi[6] = the.get("cap_nhat", cells[6])
            m = re.search(r"`([^`]+)`", cells[5])
            if not m or m.group(1) != rel:
                moi[5] = re.sub(r"`[^`]+`", "`" + rel + "`", cells[5], count=1) if m else "`" + rel + "`"
        elif len(cells) == 5 and "-KN-" in ma:   # bảng kỹ năng
            if ma not in kn:
                loi.append(f"{ma}: có dòng kỹ năng trong MUC-LUC nhưng không thấy SKILL.md mã này")
                continue
            i = kn[ma]
            moi[1] = i["ten"]
            moi[2] = i["phien_ban"]
            moi[4] = re.sub(r"_goi-cai-dat/" + re.escape(i["ten"]) + r"_[0-9.]+\.zip",
                            "_goi-cai-dat/" + i["ten"] + "_" + i["phien_ban"] + ".zip", cells[4])
        elif len(cells) == 4 and "-GOI-" in ma:  # bảng bản dẫn xuất: gói cài
            nguon = re.findall(MA_RE, cells[2])
            kn_ma = next((x for x in nguon if "-KN-" in x), None)
            if kn_ma and kn_ma in kn:
                i = kn[kn_ma]
                moi[1] = re.sub(r"(kỹ năng " + re.escape(i["ten"]) + r" )[0-9.]+", r"\g<1>" + i["phien_ban"], cells[1])
                moi[3] = re.sub(r"_goi-cai-dat/" + re.escape(i["ten"]) + r"_[0-9.]+\.zip",
                                "_goi-cai-dat/" + i["ten"] + "_" + i["phien_ban"] + ".zip", cells[3])
        if moi != cells:
            for k, (a, b) in enumerate(zip(cells, moi)):
                if a != b:
                    doi.append(f"{ma}: cột {k + 1} '{a}' → '{b}'")
            lines[idx] = ghep_o(moi)
    for ma, (rel, the) in sorted(tl.items()):
        if ma not in thay_ma:
            loi.append(f"{ma}: tệp {rel} có thẻ hồ sơ nhưng MUC-LUC chưa có dòng — thêm dòng vào đúng phần (cột Bản gốc ghi tay)")
    for ma, i in sorted(kn.items()):
        if ma not in thay_ma:
            loi.append(f"{ma}: kỹ năng {i['dir']} chưa có dòng trong MUC-LUC")
    moi_vb = "\n".join(lines)
    if doi:
        ngay = ngay or hom_nay().isoformat()
        moi_vb = re.sub(r"(Sinh tự động từ thẻ hồ sơ của các tệp ngày )\d{4}-\d{2}-\d{2}", r"\g<1>" + ngay, moi_vb, count=1)
    return moi_vb, doi, loi


def lenh_muc_luc(a):
    moi, doi, loi = cap_nhat_muc_luc(a.root, a.ngay)
    for x in doi:
        print("ĐỔI   ", x)
    for x in loi:
        print("LỖI   ", x)
    if a.ra:
        os.makedirs(a.ra, exist_ok=True)
        with open(os.path.join(a.ra, "MUC-LUC.md"), "w", encoding="utf-8", newline="") as f:
            f.write(moi)
        print("Đã ghi", os.path.join(a.ra, "MUC-LUC.md"))
    print(f"Tổng: {len(doi)} ô đổi, {len(loi)} lỗi")
    return 1 if loi else 0


# ---------------------------------------------------------------- gói cài
def kiem_goi(root):
    """So mỗi kỹ năng với gói trong _goi-cai-dat.
    Trả về (lỗi, cảnh báo, thông tin, cần đóng gói). Kỹ năng ghi "Không đóng gói" không cần gói."""
    loi, cb, tt, can = [], [], [], []
    thu_muc_goi = os.path.join(root, "_goi-cai-dat")
    goi_co = set(os.listdir(thu_muc_goi)) if os.path.isdir(thu_muc_goi) else set()
    goi_dung = set()
    for d in thu_muc_ky_nang(root):
        i = thong_tin_ky_nang(root, d)
        if not i["phien_ban"]:
            loi.append(f"{d}/SKILL.md không có dòng 'Phiên bản kỹ năng X · Mã Y'")
            continue
        ten_goi = f"{i['ten']}_{i['phien_ban']}.zip"
        goi_dung.add(ten_goi)
        if i["chua_cai"]:
            if ten_goi in goi_co:
                cb.append(f"{d}/SKILL.md ghi 'Không đóng gói' nhưng đã có gói {ten_goi} — bỏ chữ 'Không đóng gói', hoặc bỏ gói, qua phiếu")
            else:
                tt.append(f"kỹ năng {i['ten']} {i['phien_ban']} chủ đích không đóng gói (chỉ dùng qua junction)")
            continue
        if ten_goi not in goi_co:
            loi.append(f"thiếu gói {ten_goi} cho {d}")
            can.append(i)
            continue
        with zipfile.ZipFile(os.path.join(thu_muc_goi, ten_goi)) as z:
            trong = {n[len(i["ten"]) + 1:]: z.read(n) for n in z.namelist()
                     if n.startswith(i["ten"] + "/") and not n.endswith("/")}
        ngoai = {f: open(os.path.join(root, d, f), "rb").read() for f in tep_ky_nang(root, d)}
        if set(trong) != set(ngoai) or any(bam(trong[f]) != bam(ngoai[f]) for f in ngoai):
            khac = sorted(set(trong) ^ set(ngoai)) + sorted(f for f in set(trong) & set(ngoai) if bam(trong[f]) != bam(ngoai[f]))
            loi.append(f"gói {ten_goi} khác bản gốc trong kho: {', '.join(khac)}")
            can.append(i)
    for g in sorted(goi_co - goi_dung):
        if g.endswith(".zip"):
            cb.append(f"gói {g} không ứng với phiên bản kỹ năng nào hiện hành — bản cũ, chuyển vào Thùng rác qua phiếu")
    return loi, cb, tt, can


def dong_goi(root, i, ra):
    os.makedirs(ra, exist_ok=True)
    p = os.path.join(ra, f"{i['ten']}_{i['phien_ban']}.zip")
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        for f in tep_ky_nang(root, i["dir"]):
            z.write(os.path.join(root, i["dir"], f), i["ten"] + "/" + f)
    return p


def lenh_dong_goi(a):
    loi, cb, tt, can = kiem_goi(a.root)
    for x in loi:
        print("LỖI   ", x)
    for x in cb:
        print("CẢNH BÁO", x)
    for x in tt:
        print("BỎ QUA ", x)
    if not can:
        print("Mọi gói đã khớp bản gốc; không cần đóng gói.")
        return 0
    if not a.ra:
        print("Thêm --ra THƯ-MỤC để đóng gói.")
        return 1
    for i in can:
        print("ĐÃ ĐÓNG GÓI", dong_goi(a.root, i, a.ra))
    return 0


# ---------------------------------------------------------------- kỹ năng đã cài
def danh_sach_ban_cai(ban_cai):
    """--ban-cai nhận một chuỗi, hoặc danh sách chuỗi (lặp tham số); mỗi chuỗi có thể nối nhiều thư mục bằng ";"."""
    if not ban_cai:
        return []
    if isinstance(ban_cai, str):
        ban_cai = [ban_cai]
    ra = []
    for x in ban_cai:
        for y in str(x).split(";"):
            y = y.strip()
            if y and y not in ra:
                ra.append(y)
    return ra


def kiem_ban_cai(root, ban_cai):
    """Trả về (lỗi, thông tin). Kỹ năng ghi "Không đóng gói" dùng qua junction: có trong bản cài
    là đúng, không báo; không thấy thì báo thông tin.
    ban_cai: một hoặc nhiều thư mục chứa kỹ năng đã cài (junction cấp máy, cấp dự án...);
    mỗi kỹ năng được tìm ở thư mục đầu tiên có nó. Đường tắt (junction, symlink) đọc như thư mục thường."""
    loi, tt = [], []
    cac_noi = danh_sach_ban_cai(ban_cai)
    for d in thu_muc_ky_nang(root):
        i = thong_tin_ky_nang(root, d)
        dich = next((os.path.join(n, i["ten"]) for n in cac_noi if os.path.isdir(os.path.join(n, i["ten"]))), None)
        if i["chua_cai"]:
            if not dich:
                tt.append(f"kỹ năng {i['ten']} ghi 'Không đóng gói' nhưng chưa có junction trong bản cài")
            continue
        if not dich:
            loi.append(f"kỹ năng {i['ten']} {i['phien_ban']} chưa cài (không thấy trong bản cài: {'; '.join(cac_noi)})")
            continue
        for f in tep_ky_nang(root, d):
            q = os.path.join(dich, f)
            if not os.path.exists(q):
                loi.append(f"kỹ năng {i['ten']}: bản cài thiếu {f}")
            elif bam_tep(q) != bam_tep(os.path.join(root, d, f)):
                loi.append(f"kỹ năng {i['ten']}: bản cài khác bản kho ở {f} (cần cài lại {i['phien_ban']})")
    return loi, tt


# ---------------------------------------------------------------- phiếu
def phien_ban_hien_hanh(root):
    kq = {ma: the.get("phien_ban") for ma, (rel, the) in tai_lieu_co_the(root).items()}
    for d in thu_muc_ky_nang(root):
        i = thong_tin_ky_nang(root, d)
        if i["ma"]:
            kq[i["ma"]] = i["phien_ban"]
    return kq


def kiem_phieu_cho(root, nay):
    """Tuổi phiếu chờ duyệt và số phiên bản 'x.y.z → a.b.c' lệch bản hiện hành."""
    cb = []
    hien = phien_ban_hien_hanh(root)
    d = os.path.join(root, "_cho-duyet")
    if not os.path.isdir(d):
        return cb
    for f in sorted(os.listdir(d)):
        if not f.startswith("PDX-"):
            continue
        t = doc(os.path.join(d, f))
        m = re.search(r"Lập:\s*(\d{1,2})/(\d{1,2})/(\d{4})", t)
        tuoi = ""
        if m:
            lap = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            tuoi = f", lập {(nay - lap).days} ngày trước"
        cb.append(f"phiếu chờ duyệt: {f}{tuoi}")
        trong_lich_su = False
        for so, line in enumerate(t.splitlines(), 1):
            if re.match(r"^#+\s*Bản sửa \d+ — đã sửa gì|^\*\*Bản sửa \d+ — đã sửa gì", line):
                trong_lich_su = True
            elif re.match(r"^#+\s", line) or line.startswith("**Quan hệ"):
                trong_lich_su = False
            if trong_lich_su:
                continue          # phần ghi lịch sử sửa phiếu dùng số cũ có chủ đích
            if "tính lại" in line:
                continue          # câu điều kiện: số sẽ tính lại khi thực hiện
            for mm in re.finditer(r"(\d+\.\d+\.\d+)\s*→\s*\**(\d+\.\d+\.\d+)", line):
                truoc = line[:mm.start()]
                mas = re.findall(MA_RE, truoc[-90:])
                if not mas:
                    continue
                ma = mas[-1]
                if ma in hien and hien[ma] and hien[ma] != mm.group(1):
                    cb.append(f"  {f} dòng {so}: {ma} ghi {mm.group(1)} → {mm.group(2)} nhưng bản hiện hành là {hien[ma]}")
    return cb


def kiem_phieu_da_xu_ly(root):
    cb = []
    d = os.path.join(root, "_nhat-ky")
    if not os.path.isdir(d):
        return cb
    nhat_ky = ""
    for top in os.listdir(root):
        p = os.path.join(root, top, "NHAT-KY.md")
        if os.path.exists(p):
            nhat_ky += doc(p)
    sao_luu = os.listdir(os.path.join(root, "_sao-luu")) if os.path.isdir(os.path.join(root, "_sao-luu")) else []
    for f in sorted(os.listdir(d)):
        m = re.match(r"PDX-(\d{4})-(\d{3})", f)
        if not m:
            continue
        ma = f"PĐX-{m.group(1)}-{m.group(2)}"
        t = doc(os.path.join(d, f))
        if ma not in nhat_ky:
            cb.append(f"{f}: không thấy mục {ma} trong NHAT-KY của hồ sơ nào")
        if not any(f"PDX-{m.group(1)}-{m.group(2)}" in s for s in sao_luu) and "không có dữ liệu để sao lưu" not in t.lower():
            cb.append(f"{f}: không thấy tệp sao lưu trước phiếu trong _sao-luu")
    return cb


# ---------------------------------------------------------------- thư viện văn bản pháp luật
THU_VIEN = "van-ban-phap-luat"
MUC_LUC_TV = THU_VIEN + "/MUC-LUC-THU-VIEN.md"   # mục lục thư viện, tách khỏi MUC-LUC từ PĐX-2026-073
NHOM_HOP_LE = ("1-qppl", "2-van-ban-ap-dung", "3-huong-dan-giai-dap")
TINH_TRANG_HOP_LE = ("chưa hiệu lực", "còn hiệu lực", "hết hiệu lực một phần", "hết hiệu lực")
# Định dạng tệp trong thư mục văn bản (00-QUY-CHE mục 14, PĐX-2026-021): tệp gốc original.* chỉ .doc/.docx/.md;
# tệp kèm khác chỉ .md (toàn văn), .yaml (sua-doi.yaml, hieu-luc-rieng.yaml — PĐX-2026-063) hoặc bản chuyển đổi
# ban-chuyen-doi[.N].docx (PĐX-2026-030). Tệp PDF có trước quy tắc giữ nguyên, liệt kê đích danh.
DUOI_GOC_HOP_LE = (".doc", ".docx", ".md")
DUOI_KEM_HOP_LE = (".md", ".yaml")
TEP_YAML_HOP_LE = ("sua-doi.yaml", "hieu-luc-rieng.yaml")
# Bảng hiệu lực riêng từng điều, khoản (00-QUY-CHE mục 14, QD-HT-66; PĐX-2026-063). Cùng quy tắc dạng với
# scripts/hieu_luc_rieng.py của hệ thống pháp lý; mã nút có thật trong kho ngữ liệu kiểm ở cổng của hệ thống (B2),
# vì kho không giữ kho ngữ liệu.
HLR_KHOA_DS = "hieu_luc_rieng"
HLR_TRUONG = ("nut", "ngay_hieu_luc", "dieu_kien", "ngay_het_hieu_luc", "can_cu", "ghi_chu")
HLR_TRUONG_CUOI = ("nguoi_duyet", "so_phieu")
RE_MA_NUT = re.compile(r"^[A-Z]+\d+[A-Za-z]?-\d{4}-[A-Z0-9-]+(::[A-Za-z0-9-]+)+$")
BAN_CHUYEN_DOI = re.compile(r"^ban-chuyen-doi(\.\d+)?\.docx$")
TEP_GIU_NGOAI_LE = (
    "van-ban-phap-luat/dau-tu/1-qppl/03-2021-TT-BKHDT/original.3.pdf",
    "van-ban-phap-luat/dau-tu/1-qppl/24-2026-QH16/ban-quet-da-ky.pdf",
)
TEN_CHU_DE = {"dau-tu": "đầu tư", "dat-dai": "đất đai", "nha-o": "nhà ở",
              "kinh-doanh-bds": "kinh doanh bất động sản", "xay-dung": "xây dựng",
              "quy-hoach": "quy hoạch", "dau-thau": "đấu thầu", "lien-linh-vuc": "liên lĩnh vực"}
CHUA_GHI, CHUA_KT = "chưa ghi", "chưa kiểm tra"

# Quy tắc mã văn bản K1 (00-QUY-CHE mục 14): doc_id = <mã loại><số>-<năm>-<ký hiệu cơ quan>[-<mã tỉnh>][-<n>].
# Cùng logic với scripts/ids.py của hệ thống pháp lý; khi khác nhau, quy chế là căn cứ.
MA_LOAI_VB = {"Luật": "L", "Bộ luật": "BL", "Nghị quyết": "NQ", "Pháp lệnh": "PL", "Nghị định": "ND",
              "Quyết định": "QD", "Thông tư": "TT", "Thông tư liên tịch": "TTLT", "Chỉ thị": "CT",
              "Công văn": "CV", "Thông báo": "TB", "Hướng dẫn": "HD", "Văn bản hợp nhất": "VBHN"}
MA_TINH_VB = {"Hà Nội": "HN", "Hải Phòng": "HP", "Quảng Trị": "QT", "Đồng Nai": "DNAI",
              "Cần Thơ": "CT", "Cà Mau": "CM", "Thành phố Hồ Chí Minh": "HCM"}
RE_SO_HIEU = re.compile(r"^\s*(\d+[A-Za-z]?)\s*/\s*(?:(\d{4})\s*/\s*)?([^/\s]+)\s*$")


def bo_dau_vb(s):
    import unicodedata
    s = str(s).replace("Đ", "D").replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def ma_k1(the):
    """(doc_id theo K1, thư mục theo số hiệu) tính từ thẻ văn bản; ném ValueError kèm lý do."""
    sh, loai = the.get("so_hieu", ""), str(the.get("loai", "")).strip()
    if loai not in MA_LOAI_VB:
        raise ValueError(f"loại '{loai}' chưa có mã loại (thêm qua phiếu)")
    ml = MA_LOAI_VB[loai]
    m = RE_SO_HIEU.match(sh)
    if not m:
        raise ValueError(f"số hiệu '{sh}' không đúng dạng <số>/<năm>/<ký hiệu>")
    so, nam, kh = m.group(1), m.group(2), m.group(3)
    nam = nam or (the.get("ngay_ban_hanh") or "")[:4]
    if not re.fullmatch(r"\d{4}", nam or ""):
        raise ValueError(f"số hiệu '{sh}' không có năm và thẻ thiếu ngay_ban_hanh")
    cq = [p for p in (bo_dau_vb(x).upper() for x in kh.split("-") if x) if p != ml]
    if not cq:
        raise ValueError(f"ký hiệu '{kh}' không có cơ quan ban hành")
    ma = f"{ml}{so}-{nam}-{'-'.join(cq)}"
    dg = (the.get("dia_gioi") or "toàn quốc").strip()
    if dg.lower() != "toàn quốc":
        if dg not in MA_TINH_VB:
            raise ValueError(f"địa giới '{dg}' chưa có mã tỉnh (thêm qua phiếu)")
        ma += "-" + MA_TINH_VB[dg]
    return ma, bo_dau_vb(f"{so}-{nam}-{kh}").upper()


def kiem_k1(vb):
    """Kiểm doc_id và thư mục của mọi thẻ văn bản theo K1. Trả về danh sách lỗi."""
    loi, da_co = [], {}
    for thu_muc, rel, the, kem in vb:
        sh = the.get("so_hieu", rel)
        di = the.get("doc_id", "")
        if not di:
            loi.append(f"văn bản {sh}: thẻ thiếu 'doc_id' ({rel})")
            continue
        try:
            ma, tm = ma_k1(the)
        except ValueError as e:
            loi.append(f"văn bản {sh}: không tính được mã K1 — {e}")
            continue
        if di != ma and not re.fullmatch(re.escape(ma) + r"-\d+", di):
            loi.append(f"văn bản {sh}: doc_id '{di}' khác mã theo K1 '{ma}' (mã đã cấp không đổi: sửa qua phiếu)")
        if thu_muc.split("/")[-1] != tm:
            loi.append(f"văn bản {sh}: thư mục '{thu_muc.split('/')[-1]}' khác thư mục theo số hiệu '{tm}'")
        if di in da_co:
            loi.append(f"văn bản {sh}: doc_id '{di}' trùng với văn bản {da_co[di]}")
        da_co.setdefault(di, sh)
    return loi


def doc_the_van_ban(p):
    """Đọc thẻ văn bản (YAML phẳng ở đầu tệp, có khóa so_hieu). Trả về dict hoặc None.
    Danh sách viết dạng [] hoặc các dòng '  - "x"' dưới khóa."""
    try:
        t = doc(p)
    except (UnicodeDecodeError, OSError):
        return None
    if not t.startswith("---"):
        return None
    end = t.find("\n---", 3)
    if end < 0:
        return None
    the, khoa = {}, None
    for line in t[3:end].splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if m:
            khoa, v = m.group(1), m.group(2).strip()
            if v == "[]":
                the[khoa] = []
            elif v.startswith("[") and v.endswith("]"):
                the[khoa] = [bo_ngoac(x) for x in v[1:-1].split(",") if x.strip()]
            else:
                the[khoa] = bo_ngoac(v) if v else ""
            continue
        m = re.match(r"^\s+-\s*(.*)$", line)
        if m and khoa:
            if not isinstance(the.get(khoa), list):
                the[khoa] = []
            the[khoa].append(bo_ngoac(m.group(1)))
    return the if "so_hieu" in the else None


def van_ban_thu_vien(root):
    """[(thư mục văn bản, đường dẫn ghi chú, thẻ, [tệp kèm])] cho mọi văn bản trong thư viện.
    Ghi chú là tệp .md cùng tên thư mục; tệp kèm là các tệp khác ở thư mục đó (không tính hinh/)."""
    kq = []
    base = os.path.join(root, THU_VIEN)
    if not os.path.isdir(base):
        return kq
    for rel in moi_tep(root):
        parts = rel.split("/")
        if parts[0] != THU_VIEN or not rel.endswith(".md") or len(parts) != 5:
            continue
        if parts[-1][:-3] != parts[-2]:
            continue
        the = doc_the_van_ban(os.path.join(root, rel))
        if not the:
            continue
        thu_muc = "/".join(parts[:-1])
        kem = sorted(f for f in os.listdir(os.path.join(root, thu_muc))
                     if os.path.isfile(os.path.join(root, thu_muc, f)) and f != parts[-1])
        kq.append((thu_muc, rel, the, kem))
    return sorted(kq, key=lambda x: (x[2].get("chu_de_chinh", ""), x[2].get("nhom", ""), x[2].get("so_hieu", "")))


def dong_thu_vien(thu_muc, rel, the, kem):
    tep = "`" + rel + "`"
    for f in kem:
        nhan = ("gốc" if f.startswith("original.") else "bản chuyển đổi" if BAN_CHUYEN_DOI.match(f)
                else "bảng sửa đổi" if f == "sua-doi.yaml" else "hiệu lực riêng" if f == "hieu-luc-rieng.yaml"
                else "toàn văn")
        tep += f" · {nhan} `{thu_muc}/{f}`"
    return ghep_o([the.get("so_hieu", ""), the.get("ten", ""), the.get("loai", ""), the.get("nhom", ""),
                   the.get("chu_de_chinh", ""), the.get("tinh_trang") or CHUA_GHI,
                   the.get("ngay_kiem_tra") or CHUA_KT, tep])


def sinh_thu_vien(root, ngay=None):
    """Sinh mục lục thư viện (MUC_LUC_TV) và các trang chủ đề từ thẻ văn bản.
    Trả về ({đường dẫn: nội dung mới} cho tệp đổi, danh sách mô tả thay đổi, danh sách lỗi)."""
    ngay = ngay or hom_nay().isoformat()
    vb = van_ban_thu_vien(root)
    moi, doi, loi = {}, [], []
    # 1. mục lục thư viện
    p = os.path.join(root, MUC_LUC_TV)
    if not os.path.exists(p):
        loi.append(f"không có {MUC_LUC_TV} (mục lục thư viện)")
    else:
        goc = doc(p)
        lines = goc.split("\n")
        try:
            tieu_de = next(i for i, x in enumerate(lines) if x.startswith("| Số hiệu |"))
        except StopIteration:
            loi.append(f"{MUC_LUC_TV} không có bảng '| Số hiệu |'")
        else:
            bd = tieu_de + 2
            kt = bd
            while kt < len(lines) and lines[kt].startswith("|"):
                kt += 1
            cu = lines[bd:kt]
            hang = [dong_thu_vien(*x) for x in vb]
            if cu != hang:
                for x in sorted(set(cu) - set(hang)):
                    doi.append("MUC-LUC-THU-VIEN bỏ dòng: " + x)
                for x in sorted(set(hang) - set(cu)):
                    doi.append("MUC-LUC-THU-VIEN thêm dòng: " + x)
                lines[bd:kt] = hang
                moi[MUC_LUC_TV] = "\n".join(lines)
    # 2. trang chủ đề
    chu_de = {}
    for x in vb:
        the = x[2]
        for cd in [the.get("chu_de_chinh", "")] + list(the.get("chu_de_phu") or []):
            if cd:
                chu_de.setdefault(cd, []).append(x)
    thu_muc_cd = os.path.join(root, THU_VIEN, "chu-de")
    co_san = set(f[:-3] for f in os.listdir(thu_muc_cd) if f.endswith(".md")) if os.path.isdir(thu_muc_cd) else set()
    for cd, ds in sorted(chu_de.items()):
        rel = f"{THU_VIEN}/chu-de/{cd}.md"
        bang = ["| Số hiệu | Văn bản | Loại | Nhóm | Tình trạng | Ngày hiệu lực |", "|---|---|---|---|---|---|"]
        for thu_muc, ghi_chu, the, kem in sorted(ds, key=lambda x: (x[2].get("nhom", ""), x[2].get("so_hieu", ""))):
            stem = ghi_chu.rsplit("/", 1)[1][:-3]
            bang.append(ghep_o([the.get("so_hieu", ""), f"[[{stem}|{the.get('ten', '')}]]", the.get("loai", ""),
                                the.get("nhom", ""), the.get("tinh_trang") or CHUA_GHI, the.get("ngay_hieu_luc", "")]))
        p_cd = os.path.join(root, rel)
        if os.path.exists(p_cd):
            cu = doc(p_cd)
            dong_cu = cu.split("\n")
            i_bang = next((i for i, x in enumerate(dong_cu) if x.startswith("| Số hiệu |")), None)
            if i_bang is not None:
                j = i_bang
                while j < len(dong_cu) and dong_cu[j].startswith("|"):
                    j += 1
                if dong_cu[i_bang:j] == bang:
                    continue
                dau_trang = "\n".join(dong_cu[:i_bang])
                cuoi_trang = "\n".join(dong_cu[j:])
                dau_trang = re.sub(r"(sinh tự động từ thẻ văn bản ngày )\d{4}-\d{2}-\d{2}", r"\g<1>" + ngay, dau_trang, count=1)
                moi[rel] = dau_trang + "\n" + "\n".join(bang) + "\n" + cuoi_trang
                doi.append(f"{rel}: bảng đổi")
                continue
        ten = TEN_CHU_DE.get(cd)
        if not ten:
            loi.append(f"chủ đề {cd}: chưa có tên hiển thị trong công cụ; thêm vào TEN_CHU_DE hoặc sửa tay tiêu đề trang qua phiếu")
            ten = cd
        moi[rel] = (f"# Chủ đề: {ten}\n\nTrang dẫn xuất, sinh tự động từ thẻ văn bản ngày {ngay}; không sửa tay "
                    f"(00-QUY-CHE mục 14). Gồm văn bản có chủ đề chính hoặc chủ đề phụ là `{cd}`.\n\n"
                    + "\n".join(bang) + "\n")
        doi.append(f"{rel}: trang mới")
    for cd in sorted(co_san - set(chu_de)):
        doi.append(f"{THU_VIEN}/chu-de/{cd}.md: không còn văn bản nào thuộc chủ đề này — cân nhắc bỏ trang qua phiếu")
    return moi, doi, loi


def _chuoi_ngoac_kep(v):
    """Giá trị YAML trong ngoặc kép → chuỗi (thoát ký tự như JSON). Sai → ValueError."""
    return json.loads('"' + v + '"')


def doc_hieu_luc_rieng(text):
    """Đọc hieu-luc-rieng.yaml theo DẠNG CHẶT (chỉ thư viện chuẩn): ngoài dòng trống và dòng chú thích '#', chỉ có
    'hieu_luc_rieng:', rồi các dòng '  - khóa: "giá trị"' (mở một dòng của bảng) và '    khóa: "giá trị"', cuối tệp
    'nguoi_duyet: "…"', 'so_phieu: "…"'. Mọi giá trị ghi trong ngoặc kép (kể cả rỗng ""). Trả (các dòng của bảng
    [(số dòng tệp, dict)], khóa ở gốc {khóa: giá trị}, lỗi)."""
    cac_dong, goc, loi, trang_thai = [], {}, [], "dau"
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.rstrip() == HLR_KHOA_DS + ":":
            if trang_thai != "dau":
                loi.append(f"dòng {i}: '{HLR_KHOA_DS}:' lặp lại hoặc không đứng trước các dòng của bảng")
            trang_thai = "ds"
            continue
        m = re.match(r'^(  - |    |)(\w+): "(.*)"\s*$', line)
        if not m:
            loi.append(f"dòng {i}: không đúng dạng (khóa: \"giá trị\", giá trị trong ngoặc kép; dòng của bảng "
                       "thụt 2 dấu cách và gạch đầu dòng, trường tiếp theo thụt 4 dấu cách)")
            continue
        thut, khoa, v = m.groups()
        try:
            v = _chuoi_ngoac_kep(v)
        except ValueError:
            loi.append(f"dòng {i}: giá trị của {khoa} có ký tự thoát sai")
            continue
        if thut == "  - " and trang_thai == "ds":
            cac_dong.append((i, {khoa: v}))
        elif thut == "    " and trang_thai == "ds" and cac_dong:
            if khoa in cac_dong[-1][1]:
                loi.append(f"dòng {i}: trường {khoa} lặp trong cùng một dòng của bảng")
            cac_dong[-1][1][khoa] = v
        elif thut == "":
            if khoa in goc:
                loi.append(f"dòng {i}: khóa {khoa} lặp")
            goc[khoa] = v
            trang_thai = "cuoi" if trang_thai != "dau" else trang_thai
        else:
            loi.append(f"dòng {i}: dòng của bảng nằm ngoài danh sách {HLR_KHOA_DS} hoặc sau phần cuối tệp")
    if trang_thai == "dau":
        loi.append(f"thiếu danh sách {HLR_KHOA_DS}")
    return cac_dong, goc, loi


def kiem_hieu_luc_rieng(text, doc_id):
    """Lỗi dạng của một hieu-luc-rieng.yaml (00-QUY-CHE mục 14): đủ 6 trường, không trường lạ; nut, can_cu đúng dạng
    mã nút, nut thuộc chính văn bản (doc_id của thẻ), không trùng; ngày YYYY-MM-DD; ngày hiệu lực trống thì có
    dieu_kien; ngày hết sau ngày hiệu lực; có nguoi_duyet, so_phieu; không khóa lạ ở gốc. Mã nút có thật không kiểm
    ở đây (cổng hệ thống, B2)."""
    cac_dong, goc, loi = doc_hieu_luc_rieng(text)
    la = sorted(set(goc) - set(HLR_TRUONG_CUOI))
    if la:
        loi.append(f"khóa lạ ở gốc tệp {la}")
    for k in HLR_TRUONG_CUOI:
        if not goc.get(k, "").strip():
            loi.append(f"thiếu {k} (tệp vào, đổi qua phiếu)")
    if not cac_dong and f"thiếu danh sách {HLR_KHOA_DS}" not in loi:
        loi.append(f"{HLR_KHOA_DS} phải có ít nhất một dòng")
    da_co = {}
    for so, r in cac_dong:
        o = f"dòng {so}"
        thieu = [k for k in HLR_TRUONG if k not in r]
        if thieu:
            loi.append(f"{o}: thiếu trường {thieu}")
        la = sorted(set(r) - set(HLR_TRUONG))
        if la:
            loi.append(f"{o}: trường lạ {la}")
        nut = r.get("nut", "").strip()
        if not RE_MA_NUT.match(nut):
            loi.append(f"{o}: nut {nut!r} không đúng dạng <doc_id>::<đường dẫn>")
        else:
            if doc_id and nut.split("::", 1)[0] != doc_id:
                loi.append(f"{o}: nut {nut} không thuộc văn bản {doc_id} của thư mục")
            if nut in da_co:
                loi.append(f"{o}: nut {nut} trùng dòng {da_co[nut]}")
            da_co.setdefault(nut, so)
        if not RE_MA_NUT.match(r.get("can_cu", "").strip()):
            loi.append(f"{o}: can_cu {r.get('can_cu', '')!r} không đúng dạng <doc_id>::<đường dẫn>")
        ngay = {}
        for k in ("ngay_hieu_luc", "ngay_het_hieu_luc"):
            v = r.get(k, "").strip()
            try:
                ngay[k] = datetime.date.fromisoformat(v) if v else None
            except ValueError:
                loi.append(f"{o}: {k} {v!r} không phải ngày YYYY-MM-DD")
                ngay[k] = None
        if "ngay_hieu_luc" in r and not r["ngay_hieu_luc"].strip() and not r.get("dieu_kien", "").strip():
            loi.append(f"{o}: ngay_hieu_luc trống thì phải ghi dieu_kien (nguyên văn sự kiện)")
        if ngay["ngay_hieu_luc"] and ngay["ngay_het_hieu_luc"] and ngay["ngay_het_hieu_luc"] <= ngay["ngay_hieu_luc"]:
            loi.append(f"{o}: ngay_het_hieu_luc phải sau ngay_hieu_luc")
    return loi


def so_hieu_ho_so_khac(root):
    """Số hiệu văn bản mà bảng "Văn bản pháp luật dẫn chiếu" của MUC-LUC ghi cho hồ sơ khác PLDA
    (ví dụ VBHC: 30/2020/NĐ-CP). Các văn bản này hồ sơ đó tự rà hiệu lực, nên giữ cảnh báo riêng
    thay vì gộp vào dòng tổng giao dự án hệ thống pháp lý (QD-KHO-28)."""
    p = os.path.join(root, "MUC-LUC.md")
    if not os.path.exists(p):
        return set()
    kq, trong_bang = set(), False
    for line in doc(p).split("\n"):
        if line.startswith("## "):
            trong_bang = "Văn bản pháp luật dẫn chiếu" in line
            continue
        c = tach_o(line) if trong_bang else None
        if not c or len(c) < 3 or c[1].strip() in ("Hồ sơ", "PLDA") or set(c[1]) <= set("-"):
            continue
        m = re.search(r"thẻ văn bản ([^)]+)\)", c[2])
        if m:
            kq.update(x.strip().split(",")[0].strip() for x in m.group(1).split(","))
    return kq


def kiem_thu_vien(root, nay):
    """Kiểm thẻ văn bản và các bản dẫn xuất của thư viện. Trả về (lỗi, cảnh báo, thông tin)."""
    loi, cb, ti = [], [], []
    qua_han_vb = []
    ngoai_plda = so_hieu_ho_so_khac(root)
    vb = van_ban_thu_vien(root)
    for thu_muc, rel, the, kem in vb:
        parts = thu_muc.split("/")
        sh = the.get("so_hieu", rel)
        for k in ("so_hieu", "ten", "loai", "nhom", "chu_de_chinh"):
            if not the.get(k):
                loi.append(f"văn bản {sh}: thẻ thiếu '{k}' ({rel})")
        if the.get("nhom") and the["nhom"] not in NHOM_HOP_LE:
            loi.append(f"văn bản {sh}: nhom '{the['nhom']}' không hợp lệ")
        if the.get("nhom") and the["nhom"] != parts[2]:
            loi.append(f"văn bản {sh}: nhom '{the['nhom']}' khác thư mục {parts[2]}")
        if the.get("chu_de_chinh") and the["chu_de_chinh"] != parts[1]:
            loi.append(f"văn bản {sh}: chu_de_chinh '{the['chu_de_chinh']}' khác thư mục {parts[1]}")
        tt = the.get("tinh_trang", "")
        if tt and tt not in TINH_TRANG_HOP_LE:
            loi.append(f"văn bản {sh}: tinh_trang '{tt}' không thuộc {', '.join(TINH_TRANG_HOP_LE)}")
        # Thẻ rút gọn (00-QUY-CHE mục 14, PĐX-2026-016): văn bản ngoài kho chỉ để đường ống nhận diện;
        # thiếu tình trạng hoặc ngày kiểm tra là THÔNG TIN, không phải cảnh báo.
        rut_gon = the.get("loai_the", "") == "rút gọn"
        if not tt:
            if rut_gon:
                ti.append(f"văn bản {sh}: chưa ghi tình trạng hiệu lực (tinh_trang trống)")
            elif sh in ngoai_plda:
                cb.append(f"văn bản {sh}: chưa ghi tình trạng hiệu lực (tinh_trang trống)")
            else:
                qua_han_vb.append(f"{sh} (chưa ghi tình trạng)")
        nkt = the.get("ngay_kiem_tra", "")
        if not nkt:
            if rut_gon:
                ti.append(f"văn bản {sh}: chưa kiểm tra hiệu lực (ngay_kiem_tra trống)")
            elif sh in ngoai_plda:
                cb.append(f"văn bản {sh}: chưa kiểm tra hiệu lực (ngay_kiem_tra trống)")
            else:
                qua_han_vb.append(f"{sh} (chưa kiểm)")
        else:
            try:
                if (nay - datetime.date.fromisoformat(nkt)).days > 30:
                    if sh in ngoai_plda:
                        cb.append(f"văn bản {sh}: kiểm tra hiệu lực quá 30 ngày ({nkt})")
                    else:
                        qua_han_vb.append(f"{sh} ({nkt})")
            except ValueError:
                loi.append(f"văn bản {sh}: ngay_kiem_tra '{nkt}' không đúng dạng YYYY-MM-DD")
    # định dạng tệp gốc, tệp kèm (00-QUY-CHE mục 14; PĐX-2026-021)
    for thu_muc, rel, the, kem in vb:
        sh = the.get("so_hieu", rel)
        for f in kem:
            duong = f"{thu_muc}/{f}"
            if duong in TEP_GIU_NGOAI_LE:
                continue
            if BAN_CHUYEN_DOI.match(f):
                continue
            duoi = os.path.splitext(f)[1].lower()
            hop_le = DUOI_GOC_HOP_LE if f.startswith("original.") else DUOI_KEM_HOP_LE
            if duoi not in hop_le:
                loi.append(f"văn bản {sh}: tệp {f} sai định dạng (tệp gốc chỉ .doc, .docx, .md; tệp kèm chỉ .md, .yaml — 00-QUY-CHE mục 14)")
            elif duoi == ".yaml" and f not in TEP_YAML_HOP_LE:
                loi.append(f"văn bản {sh}: tệp {f} — tệp .yaml chỉ là {' hoặc '.join(TEP_YAML_HOP_LE)} (00-QUY-CHE mục 14)")
            elif f == "hieu-luc-rieng.yaml":
                for x in kiem_hieu_luc_rieng(doc(os.path.join(root, duong)), the.get("doc_id", "")):
                    loi.append(f"văn bản {sh}: hieu-luc-rieng.yaml {x} (00-QUY-CHE mục 14)")
    # mã băm từng phần (00-QUY-CHE mục 14; PĐX-2026-030)
    for thu_muc, rel, the, kem in vb:
        sh = the.get("so_hieu", rel)
        cac_phan = the.get("sha256_cac_phan")
        can_bam = [f for f in kem if f.startswith("original.") or BAN_CHUYEN_DOI.match(f)]
        if not cac_phan:
            if len(can_bam) > 1:
                ti.append(f"văn bản {sh}: chưa có sha256_cac_phan ({len(can_bam)} tệp)")
            continue
        da_ghi = {}
        for dong in cac_phan:
            ten, _, ma = dong.partition(":")
            da_ghi[ten] = ma
        for f in can_bam:
            if f not in da_ghi:
                loi.append(f"văn bản {sh}: tệp {f} thiếu trong sha256_cac_phan")
        for ten, ma in da_ghi.items():
            p = os.path.join(root, thu_muc, ten)
            if not os.path.isfile(p):
                loi.append(f"văn bản {sh}: sha256_cac_phan ghi tệp không có: {ten}")
            elif bam_tep(p) != ma:
                loi.append(f"văn bản {sh}: mã băm {ten} khác sha256_cac_phan")
    # mã văn bản theo K1 (00-QUY-CHE mục 14; PĐX-2026-017)
    loi += kiem_k1(vb)
    # thư mục văn bản thiếu ghi chú mang thẻ
    co_the = set(x[0] for x in vb)
    for rel in moi_tep(root):
        parts = rel.split("/")
        if parts[0] == THU_VIEN and len(parts) >= 5 and parts[2] in NHOM_HOP_LE:
            if "/".join(parts[:4]) not in co_the:
                loi.append(f"thư mục văn bản {'/'.join(parts[:4])} không có ghi chú {parts[3]}.md mang thẻ văn bản")
                co_the.add("/".join(parts[:4]))
    moi, doi, l2 = sinh_thu_vien(root)
    loi += l2
    if moi:
        loi.append("bản dẫn xuất của thư viện lệch thẻ văn bản (" + "; ".join(doi) + ") — sinh lại bằng thu-vien trong phiếu")
    else:
        cb += [x for x in doi if "không còn văn bản" in x]
    if qua_han_vb:
        # QD-KHO-28: rà hiệu lực thư viện là việc của dự án hệ thống pháp lý; phiên kho chỉ báo một dòng.
        ti.append(f"{len(set(x.split(' (')[0] for x in qua_han_vb))} văn bản chưa kiểm hoặc quá 30 ngày chưa kiểm hiệu lực — việc rà của dự án "
                  "hệ thống pháp lý (QD-KHO-28): " + "; ".join(qua_han_vb))
    return loi, cb, ti


def lenh_thu_vien(a):
    moi, doi, loi = sinh_thu_vien(a.root, a.ngay)
    for x in doi:
        print("ĐỔI   ", x)
    for x in loi:
        print("LỖI   ", x)
    if a.ra and moi:
        for rel, nd in moi.items():
            dst = os.path.join(a.ra, rel)
            os.makedirs(os.path.dirname(dst) or a.ra, exist_ok=True)
            with open(dst, "w", encoding="utf-8", newline="") as f:
                f.write(nd)
            print("Đã ghi", dst)
    print(f"Tổng: {len(moi)} tệp đổi, {len(loi)} lỗi")
    return 1 if loi else 0


# ---------------------------------------------------------------- kiểm tra
def lenh_kiem_tra(a):
    root = a.root
    nay = datetime.date.fromisoformat(a.hom_nay) if a.hom_nay else hom_nay()
    loi, cb, tt = [], [], []
    # 1. MUC-LUC ↔ thẻ hồ sơ
    if not os.path.exists(os.path.join(root, "MUC-LUC.md")):
        loi.append("không có MUC-LUC.md ở gốc kho")
        ml = ""
    else:
        ml = doc(os.path.join(root, "MUC-LUC.md"))
        _, doi, loi_ml = cap_nhat_muc_luc(root)
        loi += ["MUC-LUC lệch thẻ: " + x for x in doi] + loi_ml
    # 2. đường dẫn trong MUC-LUC và mục lục thư viện
    p_tv = os.path.join(root, MUC_LUC_TV)
    ml_tv = doc(p_tv) if os.path.exists(p_tv) else ""
    tat_ca = set(moi_tep(root))
    top = set(x.split("/")[0] for x in tat_ca)
    duong_dan = set()
    for m in re.finditer(r"`([^`\s]+)`", ml + "\n" + ml_tv):
        x = m.group(1).rstrip("/")
        if x.split("/")[0] in top or x in tat_ca:
            duong_dan.add(x)
            if x not in tat_ca and not any(t.startswith(x + "/") for t in tat_ca):
                loi.append(f"MUC-LUC trỏ tới {x} nhưng kho không có")
    # 3. tệp không có trong MUC-LUC
    ky_nang = thu_muc_ky_nang(root)
    for rel in sorted(tat_ca):
        parts = rel.split("/")
        if parts[0] in VUNG_KHONG_HO_SO or len(parts) == 1:
            continue
        if parts[-1] in ("NHAT-KY.md", "GHI-CHU.md") or "references" in parts or "hinh" in parts:
            continue
        if any(rel.startswith(k + "/") for k in ky_nang):
            continue      # tệp kèm kỹ năng (scripts, ...) đi theo dòng kỹ năng
        if rel not in duong_dan:
            cb.append(f"tệp {rel} không có trong MUC-LUC")
    # 4. gói cài
    l4, c4, t4, _ = kiem_goi(root)
    loi += l4
    cb += c4
    tt += t4
    # 4b. dấu "Không đóng gói" trong SKILL.md khớp cột Cài đặt của MUC-LUC
    kn_ma = {}
    for d in ky_nang:
        i = thong_tin_ky_nang(root, d)
        if i["ma"]:
            kn_ma[i["ma"]] = i
    for line in ml.split("\n"):
        c = tach_o(line)
        if c and len(c) == 5 and "-KN-" in c[0] and c[0] in kn_ma:
            o_ml = "Không đóng gói" in c[4]
            if o_ml != kn_ma[c[0]]["chua_cai"]:
                cb.append(f"{c[0]}: MUC-LUC {'ghi' if o_ml else 'không ghi'} 'Không đóng gói' nhưng SKILL.md "
                          f"{'không ghi' if o_ml else 'ghi'} — sửa cho khớp qua phiếu")
    # 5. kỹ năng đã cài
    if a.ban_cai:
        l5, t5 = kiem_ban_cai(root, a.ban_cai)
        loi += l5
        tt += t5
    else:
        tt.append("chưa đối chiếu kỹ năng đã cài (thiếu --ban-cai)")
    # 5b. thư viện văn bản pháp luật
    l6, c6, t6 = kiem_thu_vien(root, nay)
    loi += l6
    cb += c6
    tt += t6
    # 6. phiếu đã xử lý
    cb += kiem_phieu_da_xu_ly(root)
    # 7. phiếu chờ duyệt
    for x in kiem_phieu_cho(root, nay):
        (cb if x.startswith("  ") else tt).append(x.strip())
    # 8. văn bản pháp luật dẫn chiếu
    trong_bang = False
    chua, qua_han = [], []
    for line in ml.split("\n"):
        if line.startswith("## "):
            trong_bang = "Văn bản pháp luật dẫn chiếu" in line
            continue
        c = tach_o(line) if trong_bang else None
        if not c or c[0] in ("Văn bản",) or set(c[0]) <= set("-"):
            continue
        ngay_kt = c[2] if len(c) >= 4 else c[1]
        if "chưa kiểm tra" in ngay_kt:
            chua.append(c[0])
        else:
            try:
                if (nay - datetime.date.fromisoformat(ngay_kt)).days > 30:
                    qua_han.append(f"{c[0]} ({ngay_kt})")
            except ValueError:
                pass
    if chua:
        cb.append(f"{len(chua)} văn bản pháp luật dẫn chiếu chưa kiểm tra hiệu lực: " + "; ".join(chua))
    if qua_han:
        cb.append("văn bản kiểm tra hiệu lực quá 30 ngày: " + "; ".join(qua_han))
    # 9. gói Antigravity trong RAW
    nk = " ".join(doc(os.path.join(root, "_nhat-ky", f)) for f in os.listdir(os.path.join(root, "_nhat-ky"))) if os.path.isdir(os.path.join(root, "_nhat-ky")) else ""
    cd = " ".join(doc(os.path.join(root, "_cho-duyet", f)) for f in os.listdir(os.path.join(root, "_cho-duyet"))) if os.path.isdir(os.path.join(root, "_cho-duyet")) else ""
    goi_raw = sorted(set("/".join(r.split("/")[:4]) for r in tat_ca if r.startswith("RAW/antigravity/") and len(r.split("/")) > 4))
    for g in goi_raw:
        ten = g.split("/")[3]
        if ten in nk:
            continue
        (tt if ten in cd else cb).append(f"gói {g} chưa nhập" + (" (có phiếu chờ duyệt)" if ten in cd else ""))
    # báo cáo
    print(f"RÀ SOÁT KHO — {nay.isoformat()} — {len(tat_ca)} tệp trong bản chép")
    for x in loi:
        print("LỖI      ", x)
    for x in cb:
        print("CẢNH BÁO ", x)
    for x in tt:
        print("THÔNG TIN", x)
    print(f"Tổng: {len(loi)} lỗi, {len(cb)} cảnh báo, {len(tt)} thông tin")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"loi": loi, "canh_bao": cb, "thong_tin": tt}, f, ensure_ascii=False, indent=1)
    return 1 if loi else 0


# ---------------------------------------------------------------- so sánh
def anh_xa(nguon, chi=None):
    """{đường dẫn: mã băm} của một thư mục hoặc tệp .zip."""
    if os.path.isdir(nguon):
        kq = {r: bam_tep(os.path.join(nguon, r)) for r in moi_tep(nguon)}
    else:
        with zipfile.ZipFile(nguon) as z:
            kq = {n: bam(z.read(n)) for n in z.namelist() if not n.endswith("/")}
    return kq


def thu_muc_trong_zip(p):
    """Các thư mục được nén nguyên thư mục (mục 'x/' trong tệp nén)."""
    with zipfile.ZipFile(p) as z:
        return sorted(n for n in z.namelist() if n.endswith("/"))


def lenh_so_sanh(a):
    truoc = anh_xa(a.truoc)
    sau = anh_xa(a.sau)
    bo_qua = [x for x in (a.bo_qua or ".obsidian/").split(",") if x]
    sau = {k: v for k, v in sau.items() if not any(k.startswith(b) for b in bo_qua)}
    truoc = {k: v for k, v in truoc.items() if not any(k.startswith(b) for b in bo_qua)}
    if not os.path.isdir(a.truoc):
        # Tệp sao lưu chỉ chứa phạm vi phiếu: so trong phạm vi đó.
        # Phạm vi = các tệp có trong tệp sao lưu + mọi tệp nằm dưới thư mục được nén
        # nguyên thư mục (tệp nén có mục thư mục "x/"). Thư mục chỉ nén vài tệp lẻ
        # (ví dụ _cho-duyet/ chỉ có phiếu liên quan) không kéo theo tệp khác.
        pham_vi = set(truoc)
        thu_muc = thu_muc_trong_zip(a.truoc)
        if not thu_muc:
            # Tệp nén không ghi mục thư mục: xét thư mục cha trực tiếp của từng tệp (không đệ quy).
            # Tệp trong đó mà không có trong tệp nén: sửa lần cuối trước lúc tạo tệp nén là có sẵn,
            # người sao lưu cố ý không nén (ngoài phạm vi); mới hơn tệp nén là tệp mới (hiện ở THÊM).
            # Sau là tệp nén thì không xét được thời điểm: lấy cả thư mục cha như trước.
            cha = set(k.rsplit("/", 1)[0] + "/" for k in truoc if "/" in k)
            moc = os.path.getmtime(a.truoc)
            def moi_hon_moc(k):
                return not os.path.isdir(a.sau) or os.path.getmtime(os.path.join(a.sau, k)) > moc
            pham_vi |= set(k for k in sau if "/" in k and k.rsplit("/", 1)[0] + "/" in cha
                           and k not in truoc and moi_hon_moc(k))
        thu_muc = [t for t in thu_muc if not any(t.startswith(b) for b in bo_qua)]
        them_pv = [x for x in (a.pham_vi or "").split(",") if x]
        sau = {k: v for k, v in sau.items()
               if k in pham_vi or any(k.startswith(t) for t in thu_muc) or any(k == x or k.startswith(x) for x in them_pv)}
    xoa = sorted(set(truoc) - set(sau))
    them = sorted(set(sau) - set(truoc))
    doi = sorted(k for k in set(truoc) & set(sau) if truoc[k] != sau[k])
    giu = len([k for k in set(truoc) & set(sau) if truoc[k] == sau[k]])
    trong = set(x for x in (a.trong_phieu or "").split(",") if x)
    ngoai = [k for k in xoa + them + doi if trong and not any(k == t or k.startswith(t) for t in trong)]
    print("XÓA ", len(xoa), xoa)
    print("THÊM", len(them), them)
    print("ĐỔI ", len(doi), doi)
    print("GIỮ NGUYÊN", giu)
    if trong:
        print("NGOÀI PHIẾU:", ngoai if ngoai else "không có")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"xoa": xoa, "them": them, "doi": doi, "giu_nguyen": giu, "ngoai_phieu": ngoai}, f, ensure_ascii=False, indent=1)
    return 1 if ngoai else 0


# ---------------------------------------------------------------- chạy
def main(argv=None):
    # Thông báo có tiếng Việt: Windows có thể mở luồng ra bằng cp1252 và dừng ở lệnh print đầu tiên.
    for luong in (sys.stdout, sys.stderr):
        try:
            luong.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Công cụ kho tri thức D:\\CLAUDE")
    sp = ap.add_subparsers(dest="lenh", required=True)
    p = sp.add_parser("kiem-tra"); p.add_argument("--root", required=True); p.add_argument("--ban-cai", action="append")
    p.add_argument("--hom-nay"); p.add_argument("--json")
    p = sp.add_parser("muc-luc"); p.add_argument("--root", required=True); p.add_argument("--ra"); p.add_argument("--ngay")
    p = sp.add_parser("dong-goi"); p.add_argument("--root", required=True); p.add_argument("--ra")
    p = sp.add_parser("so-sanh"); p.add_argument("--truoc", required=True); p.add_argument("--sau", required=True)
    p.add_argument("--trong-phieu"); p.add_argument("--pham-vi"); p.add_argument("--bo-qua"); p.add_argument("--json")
    p = sp.add_parser("thu-vien"); p.add_argument("--root", required=True); p.add_argument("--ra"); p.add_argument("--ngay")
    a = ap.parse_args(argv)
    return {"kiem-tra": lenh_kiem_tra, "muc-luc": lenh_muc_luc, "dong-goi": lenh_dong_goi,
            "so-sanh": lenh_so_sanh, "thu-vien": lenh_thu_vien}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
