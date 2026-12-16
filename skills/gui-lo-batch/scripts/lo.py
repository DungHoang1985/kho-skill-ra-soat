"""Công cụ lô dùng chung (kỹ năng gui-lo-batch; gốc: G5 của dự án API-CLI): chạy nhiều việc qua Message Batches
(giảm 50%) có trần tiền (tự đặt nếu không ghi --tran), cache 1 giờ cho lời dặn dùng chung, ghi sổ chi chung.

Mỗi việc lô là một thư mục (thường <dự án>/lo/<tên việc>/) gồm:
    de-bai.json   model, effort, max_tokens, he_thong (tệp lời dặn), luoc_do (tệp lược đồ JSON, tùy chọn),
                  ra_du_kien (token ra dự kiến mỗi việc), cache ("1h" | "5m" | "tat"), du_an (tùy chọn)
    viec.jsonl    mỗi dòng {"id": "...", "noi_dung": "..."} (thêm "tep": ["anh.png", "tai-lieu.pdf"] nếu cần)
    kiem.py       tùy chọn: def kiem(du_lieu, viec) -> du_lieu; raise ValueError để loại kết quả sai

Lệnh:
    python lo.py kiem-de-bai <thư mục>
    python lo.py uoc-tinh    <thư mục>
    python lo.py chay        <thư mục> [--tran 2.5] [--co-lo 20] [--chac]
    python lo.py tinh-trang  <thư mục>
    python lo.py ghep        <thư mục>
    python lo.py lay-lai     <thư mục> <mã lô>
    python lo.py chi-tieu    [--tu YYYY-MM-DD] [--den YYYY-MM-DD]

Không ghi --tran thì `chay` tự đặt trần = trần lý thuyết của cả việc (mọi việc dùng hết max_tokens) x HE_SO_TRAN_TU_DAT.
`chay` thoát 0 khi xong, thoát 10 và in CHUYEN_CLAUDE_CODE: <lý do> khi chạm trần, hết tín dụng hoặc key lỗi.
Key: chỉ đọc %LOCALAPPDATA%/cong-cu-lo/khoa-anthropic.txt (một nơi, ngoài mọi dự án và ngoài kho); không dùng
ANTHROPIC_API_KEY; địa chỉ API ghi cứng. Sổ chi: %LOCALAPPDATA%/cong-cu-lo/so-chi.jsonl. Bảng giá: bang-gia.json cạnh tệp này.
"""
import argparse
import base64
import csv
import datetime
import importlib.util
import json
import math
import mimetypes
import os
import re
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parent  # thư mục scripts của kỹ năng
# Dữ liệu riêng của máy (key, sổ chi) nằm ngoài kỹ năng, ngoài mọi dự án: không bị nén gói cài, Git hay đồng bộ kéo theo.
THU_DL = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "cong-cu-lo"
FILE_KEY = Path(os.environ.get("LO_FILE_KEY") or THU_DL / "khoa-anthropic.txt")
SO_CHI = Path(os.environ.get("LO_SO_CHI") or THU_DL / "so-chi.jsonl")
BANG_GIA = json.loads((GOC / "bang-gia.json").read_text(encoding="utf-8"))
# Ghi rõ địa chỉ: phiên Claude Code / khung chat có thể đặt ANTHROPIC_BASE_URL khác (bài học doc_sach_api.py).
# Phép kiểm dùng API giả trên máy: chỉ nhận địa chỉ 127.0.0.1.
DIA_CHI_API = "https://api.anthropic.com"
_gia = os.environ.get("LO_DIA_CHI_GIA", "")
if _gia:
    if not re.match(r"^http://127\.0\.0\.1:\d+$", _gia):
        sys.exit("LO_DIA_CHI_GIA chỉ nhận http://127.0.0.1:<cổng> (API giả cho phép kiểm).")
    DIA_CHI_API = _gia
CHO_GIAY = float(os.environ.get("LO_CHO_GIAY") or 60)  # giây giữa hai lần hỏi lô đã xong chưa
MODEL_HOP_LE = ("claude-",)
EFFORT = ["low", "medium", "high", "xhigh", "max"]
CACHE = {"1h": {"type": "ephemeral", "ttl": "1h"}, "5m": {"type": "ephemeral"}, "tat": None}
_KHOA = None  # tệp khóa của thư mục việc, giữ mở đến hết tiến trình
TOI_THIEU_CACHE = 512  # token tiền tố tối thiểu để cache (Opus 5.5, Sonnet 5.5, Haiku 5.5)
LY_DO = {"tran": "cham_tran_chi_tieu", "tien": "het_tin_dung", "khoa": "key_loi_hoac_chua_co", "bo": "con_viec_bi_bo_qua",
         "dang": "dang_chay_o_tien_trinh_khac", "khong_ro": "khong_ro_lo_da_tao"}


class LoiDeBai(Exception):
    pass


# --- tiện ích -------------------------------------------------------------------------------------------

def doc_jsonl(p):
    p = Path(p)
    return [json.loads(d) for d in p.read_text(encoding="utf-8").splitlines() if d.strip()] if p.exists() else []


def ghi_dong(p, r):
    with Path(p).open("a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")


def gia_model(model):
    for x in BANG_GIA["model"]:
        if re.search(x["mau"], model or ""):
            return x
    return None


def tien_usage(model, u, lo=True):
    """USD của một yêu cầu theo usage thật: token x giá công bố (đọc/ghi cache theo TTL) x giảm giá lô."""
    g = gia_model(model)
    if not g:
        return None
    vao, doc, ghi, ra = u.get("input_tokens", 0) or 0, u.get("cache_read_input_tokens", 0) or 0, u.get("cache_creation_input_tokens", 0) or 0, u.get("output_tokens", 0) or 0
    cc = u.get("cache_creation") or {}
    g1 = cc.get("ephemeral_1h_input_tokens", 0) or 0
    gia = g.get("cao") if g.get("cao") and vao + doc + ghi > BANG_GIA["nguong_bac_cao"] else g["gia"]
    t = (vao * gia[0] + (ghi - g1) * gia[1] + g1 * gia[2] + doc * gia[3] + ra * gia[4]) / 1e6
    return t * (BANG_GIA["giam_lo"] if lo else 1)


def bay_gio():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def ngay_dia_phuong():
    return datetime.date.today().isoformat()


# --- đề bài ---------------------------------------------------------------------------------------------

def doc_de_bai(thu):
    thu = Path(thu)
    if thu.resolve() == GOC.parent or GOC.parent in thu.resolve().parents:
        raise LoiDeBai("thư mục việc nằm trong thư mục kỹ năng; chép mẫu ra thư mục dự án rồi chạy ở đó (công cụ không ghi vào kỹ năng)")
    f = thu / "de-bai.json"
    if not f.exists():
        raise LoiDeBai(f"Không có {f}")
    try:
        d = json.loads(f.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise LoiDeBai(f"de-bai.json không phải JSON: {e}")
    loi = []
    m = d.get("model")
    if not isinstance(m, str) or not m.startswith(MODEL_HOP_LE) or not gia_model(m):
        loi.append(f"model '{m}' không có trong bảng giá (scripts/bang-gia.json của kỹ năng)")
    if d.get("effort", "medium") not in EFFORT:
        loi.append(f"effort phải là một trong {EFFORT}")
    mt = d.get("max_tokens")
    if not (isinstance(mt, int) and 1 <= mt <= 128000):
        loi.append("max_tokens phải là số nguyên 1–128000")
    rd = d.get("ra_du_kien")
    if not (isinstance(rd, int) and 1 <= rd <= (mt if isinstance(mt, int) else 128000)):
        loi.append("ra_du_kien phải là số nguyên, không quá max_tokens")
    if d.get("cache", "1h") not in CACHE:
        loi.append("cache phải là 1h, 5m hoặc tat")
    ht = thu / str(d.get("he_thong") or "")
    if not d.get("he_thong") or not ht.is_file():
        loi.append(f"thiếu tệp lời dặn hệ thống he_thong ({ht})")
    luoc = None
    if d.get("luoc_do"):
        fl = thu / d["luoc_do"]
        try:
            luoc = json.loads(fl.read_text(encoding="utf-8-sig"))
            if luoc.get("type") != "object":
                loi.append("lược đồ phải có \"type\": \"object\"")
        except (OSError, json.JSONDecodeError, AttributeError) as e:
            loi.append(f"lược đồ {fl} hỏng: {e}")
    viec, ids = [], set()
    for i, v in enumerate(doc_jsonl_an_toan(thu / "viec.jsonl", loi), start=1):
        if not isinstance(v, dict) or not isinstance(v.get("id"), str) or not v["id"]:
            loi.append(f"viec.jsonl dòng {i}: thiếu id")
            continue
        if not re.match(r"^[A-Za-z0-9_-]{1,64}$", v["id"]):
            loi.append(f"viec.jsonl dòng {i}: id '{v['id']}' chỉ được chữ không dấu, số, _ và - (tối đa 64)")
        if v["id"] in ids:
            loi.append(f"viec.jsonl dòng {i}: id trùng '{v['id']}'")
        ids.add(v["id"])
        if not isinstance(v.get("noi_dung"), str) or not v["noi_dung"].strip():
            loi.append(f"viec.jsonl dòng {i}: thiếu noi_dung")
        for t in v.get("tep", []) or []:
            if not (thu / t).is_file():
                loi.append(f"viec.jsonl dòng {i}: không có tệp {t}")
            elif not re.match(r"^(image/|application/pdf$)", mimetypes.guess_type(str(t))[0] or ""):
                loi.append(f"viec.jsonl dòng {i}: tệp {t} không phải ảnh hay PDF (công cụ chỉ gửi được hai loại này)")
        viec.append(v)
    if not viec and not any("viec.jsonl" in x for x in loi):
        loi.append("viec.jsonl chưa có việc nào")
    if loi:
        raise LoiDeBai("; ".join(loi[:12]) + (f" (… và {len(loi) - 12} lỗi nữa)" if len(loi) > 12 else ""))
    kiem = None
    if (thu / "kiem.py").exists():
        spec = importlib.util.spec_from_file_location("kiem_lo", thu / "kiem.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        kiem = getattr(mod, "kiem", None)
    return {"thu": thu, "model": m, "effort": d.get("effort", "medium"), "max_tokens": mt, "ra_du_kien": rd, "cache": d.get("cache", "1h"),
            "he_thong": ht.read_text(encoding="utf-8"), "luoc_do": luoc, "viec": viec, "kiem": kiem,
            "du_an": d.get("du_an") or str(thu.parent.parent if thu.parent.name.lower() == "lo" else thu.parent),
            "ten": thu.name}


def doc_jsonl_an_toan(p, loi):
    if not Path(p).exists():
        loi.append(f"không có {p}")
        return []
    ra = []
    for i, d in enumerate(Path(p).read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not d.strip():
            continue
        try:
            ra.append(json.loads(d))
        except json.JSONDecodeError:
            loi.append(f"viec.jsonl dòng {i}: không phải JSON")
    return ra


def he_thong(db):
    khoi = {"type": "text", "text": db["he_thong"]}
    if CACHE[db["cache"]]:
        khoi["cache_control"] = CACHE[db["cache"]]
    return [khoi]


def noi_dung(db, v):
    nd = []
    for t in v.get("tep", []) or []:
        p = db["thu"] / t
        kieu = mimetypes.guess_type(p.name)[0] or ""
        b64 = base64.standard_b64encode(p.read_bytes()).decode()
        if kieu == "application/pdf":
            nd.append({"type": "document", "source": {"type": "base64", "media_type": kieu, "data": b64}})
        elif kieu.startswith("image/"):
            nd.append({"type": "image", "source": {"type": "base64", "media_type": kieu, "data": b64}})
    nd.append({"type": "text", "text": v["noi_dung"]})
    return nd


def tham_so(db, v):
    oc = {"effort": db["effort"]}
    if db["luoc_do"]:
        oc["format"] = {"type": "json_schema", "schema": db["luoc_do"]}
    return {"model": db["model"], "max_tokens": db["max_tokens"], "thinking": {"type": "adaptive"}, "output_config": oc,
            "system": he_thong(db), "messages": [{"role": "user", "content": noi_dung(db, v)}]}


# --- máy khách API ----------------------------------------------------------------------------------------

def may_khach():
    """Key chỉ từ tệp FILE_KEY. Xóa biến môi trường ANTHROPIC_* trong tiến trình này để SDK không tự lấy."""
    import anthropic
    for n in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"):
        os.environ.pop(n, None)
    try:
        k = FILE_KEY.read_text(encoding="utf-8-sig").strip()
    except OSError:
        return None
    if not k or re.search(r"\s", k):
        return None
    return anthropic.Anthropic(api_key=k, base_url=DIA_CHI_API, max_retries=3)


def la_loi_tien(e):
    s = str(e).lower()
    return "credit balance" in s or "billing" in s or getattr(e, "status_code", 0) == 402


# --- ước tính ---------------------------------------------------------------------------------------------

def dem_token(mk, db, viec_mau):
    """Đếm token vào bằng count_tokens (miễn phí): phần lời dặn dùng chung và phần riêng trung bình mỗi việc."""
    chung = mk.messages.count_tokens(model=db["model"], system=he_thong(db), messages=[{"role": "user", "content": "."}]).input_tokens
    rieng = []
    for v in viec_mau:
        n = mk.messages.count_tokens(model=db["model"], system=he_thong(db), messages=[{"role": "user", "content": noi_dung(db, v)}]).input_tokens
        rieng.append(max(0, n - chung))
    luoc = math.ceil(len(json.dumps(db["luoc_do"], ensure_ascii=False)) / 3) if db["luoc_do"] else 0  # lược đồ đi vào phần đầu, ước thô
    return chung + luoc, (sum(rieng) / len(rieng)) if rieng else 0


def uoc_tinh(db, mk, n=None):
    """Trả về dict tiền (USD, đã giảm giá lô) cho n việc."""
    n = len(db["viec"]) if n is None else n
    chung, rieng = dem_token(mk, db, db["viec"][:3])
    g = gia_model(db["model"])["gia"]
    giam = BANG_GIA["giam_lo"]
    vao_khong_cache = n * (chung + rieng) * g[0]
    ra = n * db["ra_du_kien"] * g[4]
    cache_duoc = db["cache"] != "tat" and chung >= TOI_THIEU_CACHE
    gia_ghi = g[2] if db["cache"] == "1h" else g[1]
    vao_cache = (chung * gia_ghi + max(0, n - 1) * chung * g[3] + n * rieng * g[0]) if cache_duoc and n else vao_khong_cache
    return {"so_viec": n, "token_chung": chung, "token_rieng_tb": round(rieng, 1), "cache_duoc": cache_duoc,
            "du_kien_co_cache": round((vao_cache + ra) / 1e6 * giam, 6), "du_kien_khong_cache": round((vao_khong_cache + ra) / 1e6 * giam, 6),
            "tran_ly_thuyet": round((vao_khong_cache + n * db["max_tokens"] * g[4]) / 1e6 * giam, 6),
            "moi_viec": (chung + rieng) * g[0] / 1e6 * giam, "moi_viec_ra": db["ra_du_kien"] * g[4] / 1e6 * giam, "moi_viec_ra_toi_da": db["max_tokens"] * g[4] / 1e6 * giam}


# --- chạy -------------------------------------------------------------------------------------------------

def da_chi(thu):
    return sum(x.get("usd", 0.0) for x in doc_jsonl(thu / "xong.jsonl") + doc_jsonl(thu / "bo-qua.jsonl"))


def khoa_thu_muc(thu):
    """Giữ khóa trên <thư mục việc>/dang-chay.khoa đến hết tiến trình (hệ điều hành tự nhả khi tiến trình kết thúc,
    kể cả bị ngắt). False: đang có tiến trình khác chạy việc này."""
    global _KHOA
    f = open(Path(thu) / "dang-chay.khoa", "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return False
    _KHOA = f
    return True


HE_SO_TRAN_TU_DAT = 1.2  # đệm cho phần ước tính không tính được: giá ghi cache, bậc giá cao, phần riêng dài hơn trung bình


def tran_tu_dat(db, mk):
    """Trần mặc định khi không ghi --tran: lô bình thường không bị chặn, chỉ chặn khi chi vượt xa mức có thể của cả việc
    (ví dụ công cụ lỗi gửi lặp)."""
    return round(uoc_tinh(db, mk)["tran_ly_thuyet"] * HE_SO_TRAN_TU_DAT, 6)


def chay(db, tran, co_lo=20, chac=False, gui_lai=False):
    import anthropic
    thu = db["thu"]
    mk = may_khach()
    if not mk:
        return LY_DO["khoa"]
    if not khoa_thu_muc(thu):
        return LY_DO["dang"]
    if tran is None:
        tran = tran_tu_dat(db, mk)
        print(f"Trần tự đặt: {tran} USD (trần lý thuyết của {len(db['viec'])} việc x {HE_SO_TRAN_TU_DAT}).", flush=True)
    ds = {v["id"]: v for v in db["viec"]}
    dang = thu / "dang-chay.json"
    bo_lan_nay = set()
    ut = None
    while True:
        if dang.exists():
            ma = json.loads(dang.read_text(encoding="utf-8"))["id"]
            ly = thu_lo(db, mk, ma, ds, bo_lan_nay)
            dang.replace(thu / f"da-xu-ly_{ma}.json")
            if ly:
                return ly
        xong = {x["id"] for x in doc_jsonl(thu / "xong.jsonl")}
        # Việc đã bị loại mà đã mất tiền (kết quả sai, max_tokens, kiem.py loại) không tự gửi lại ở lần chạy sau:
        # phải sửa lời dặn / kiem.py rồi lay-lai, hoặc chủ động --gui-lai-bo-qua. Việc bị loại 0 USD (lỗi, hết hạn) thì gửi lại.
        da_loai = set() if gui_lai else {x["id"] for x in doc_jsonl(thu / "bo-qua.jsonl") if (x.get("usd") or 0) > 0} - xong
        con = [v for i, v in ds.items() if i not in xong and i not in bo_lan_nay and i not in da_loai]
        if not con:
            return LY_DO["bo"] if (bo_lan_nay or da_loai & set(ds)) else None
        if ut is None:
            ut = uoc_tinh(db, mk, 1)
        moi_viec = ut["moi_viec"] + (ut["moi_viec_ra_toi_da"] if chac else ut["moi_viec_ra"])
        con_lai = tran - da_chi(thu)
        k = min(co_lo, len(con), int(con_lai // moi_viec) if moi_viec > 0 else len(con))
        if k <= 0:
            print(f"Đã chi {da_chi(thu):.4f} USD; việc sau ước {moi_viec:.4f} USD sẽ vượt trần {tran} USD.", flush=True)
            return LY_DO["tran"]
        from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
        from anthropic.types.messages.batch_create_params import Request
        yc = [Request(custom_id=v["id"], params=MessageCreateParamsNonStreaming(**tham_so(db, v))) for v in con[:k]]
        try:
            lo = mk.with_options(max_retries=0).messages.batches.create(requests=yc)  # không tự gửi lại: yêu cầu tạo lô không có khóa chống lặp
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError):
            return LY_DO["khoa"]
        except anthropic.RateLimitError:
            print("  bị giới hạn tốc độ khi tạo lô, đợi rồi thử lại", flush=True)
            time.sleep(CHO_GIAY)
            continue
        except anthropic.APIConnectionError:
            print("Mất kết nối khi tạo lô: KHÔNG RÕ lô đã được tạo hay chưa. Xem danh sách lô ở Console Anthropic trước khi chạy lại;"
                  " nếu lô đã có thì dùng lay-lai <mã lô> thay vì chạy lại.", flush=True)
            return LY_DO["khong_ro"]
        except anthropic.APIStatusError as e:
            if la_loi_tien(e):
                return LY_DO["tien"]
            raise
        tam = thu / "dang-chay.json.tam"
        tam.write_text(json.dumps({"id": lo.id, "so": len(yc), "luc": bay_gio()}), encoding="utf-8")
        tam.replace(dang)
        print(f"Đã gửi lô {lo.id}: {len(yc)} việc (ước {k * moi_viec:.4f} USD; đã chi {da_chi(thu):.4f} / trần {tran} USD)", flush=True)


def thu_lo(db, mk, ma_lo, ds, bo_lan_nay, lay_lai=False):
    """Đợi lô xong, chấm từng kết quả, ghi xong / bo-qua và một dòng sổ chi cho cả lô. lay_lai: không tính tiền lần nữa."""
    thu = db["thu"]
    while (lo := mk.messages.batches.retrieve(ma_lo)).processing_status != "ended":
        print(f"  lô {ma_lo}: đang chạy {lo.request_counts.processing}", flush=True)
        time.sleep(CHO_GIAY)
    xong = {x["id"] for x in doc_jsonl(thu / "xong.jsonl")}
    het_tien = False
    tong = {"usd": 0.0, "vao": 0, "doc": 0, "ghi": 0, "ghi1h": 0, "ra": 0, "so": 0, "model": db["model"]}
    for m in mk.messages.batches.results(ma_lo):
        i = m.custom_id
        if i in xong or i not in ds:
            continue
        r = m.result
        if r.type == "succeeded":
            th = r.message
            u = th.usage.model_dump() if hasattr(th.usage, "model_dump") else dict(th.usage)
            usd = 0.0 if lay_lai else (tien_usage(th.model or db["model"], u) or 0.0)
            if not lay_lai:
                tong["usd"] += usd; tong["so"] += 1; tong["model"] = th.model or db["model"]
                tong["vao"] += u.get("input_tokens", 0) or 0; tong["doc"] += u.get("cache_read_input_tokens", 0) or 0
                tong["ghi"] += u.get("cache_creation_input_tokens", 0) or 0; tong["ra"] += u.get("output_tokens", 0) or 0
                tong["ghi1h"] += ((u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0) or 0)
            chu = next((b.text for b in th.content if b.type == "text"), "")
            if th.stop_reason != "end_turn" or not chu:
                ghi_dong(thu / "bo-qua.jsonl", {"id": i, "lo": ma_lo, "ly_do": f"stop_reason={th.stop_reason}", "usd": round(usd, 6)})
                bo_lan_nay.add(i)
                continue
            try:
                kq = json.loads(chu) if db["luoc_do"] else chu
                if db["kiem"]:
                    kq = db["kiem"](kq, ds[i])
            except (ValueError, KeyError, TypeError) as loi:
                ghi_dong(thu / "bo-qua.jsonl", {"id": i, "lo": ma_lo, "ly_do": f"ket_qua_sai: {loi}", "usd": round(usd, 6)})
                bo_lan_nay.add(i)
                continue
            ghi_dong(thu / "xong.jsonl", {"id": i, "lo": ma_lo, "model": th.model, "usd": round(usd, 6), "usage": u, "ket_qua": kq,
                                          **({"ghi_chu": f"lấy lại từ lô {ma_lo}; tiền đã tính lần trước"} if lay_lai else {})})
        elif r.type == "errored" and la_loi_tien(getattr(r, "error", "")):
            het_tien = True
        else:
            ghi_dong(thu / "bo-qua.jsonl", {"id": i, "lo": ma_lo, "ly_do": r.type, "usd": 0.0})
            bo_lan_nay.add(i)
    if tong["so"]:
        ghi_so_chi(db, ma_lo, tong)
    print(f"  lô {ma_lo} xong: {tong['so']} việc, {tong['usd']:.4f} USD; việc này đã chi {da_chi(thu):.4f} USD", flush=True)
    return LY_DO["tien"] if het_tien else None


def ghi_so_chi(db, ma_lo, t):
    """Một dòng sổ chi chung cho mỗi lô (loại 'lo'); lệnh chi-tieu đọc lại sổ này."""
    m = {"luc": bay_gio(), "ngay": ngay_dia_phuong(), "phien": "lo:" + db["ten"], "duAn": db["du_an"], "nguon": "anthropic", "loai": "lo", "lyDo": ma_lo,
         "model": t["model"], "tien": round(t["usd"], 8), "vao": t["vao"], "docCache": t["doc"], "ghiCache": t["ghi"], "ghiCache1h": t["ghi1h"], "ra": t["ra"],
         "soViec": t["so"], "giamLo": BANG_GIA["giam_lo"], "tienKhongGiam": round(t["usd"] / BANG_GIA["giam_lo"], 8)}
    SO_CHI.parent.mkdir(parents=True, exist_ok=True)
    ghi_dong(SO_CHI, m)


# --- ghép, tình trạng ---------------------------------------------------------------------------------------

def ghep(db):
    thu = db["thu"]
    xong = sorted(doc_jsonl(thu / "xong.jsonl"), key=lambda x: x["id"])
    (thu / "ket-qua.jsonl").write_text("".join(json.dumps({"id": x["id"], "ket_qua": x["ket_qua"]}, ensure_ascii=False) + "\n" for x in xong), encoding="utf-8")
    with (thu / "ket-qua.csv").open("w", encoding="utf-8-sig", newline="") as f:  # Excel tiếng Việt: BOM, dấu ;
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "ket_qua", "usd"])
        for x in xong:
            w.writerow([x["id"], x["ket_qua"] if isinstance(x["ket_qua"], str) else json.dumps(x["ket_qua"], ensure_ascii=False), str(x.get("usd", 0)).replace(".", ",")])
    return len(xong)


def tinh_trang(db):
    thu = db["thu"]
    x, b = doc_jsonl(thu / "xong.jsonl"), doc_jsonl(thu / "bo-qua.jsonl")
    dang = (thu / "dang-chay.json").exists()
    return f"{db['ten']}: {len({v['id'] for v in x})}/{len(db['viec'])} xong · {len(b)} lần bỏ qua · đã chi {da_chi(thu):.4f} USD" + (" · có lô đang chờ" if dang else "")


def chi_tieu(tu=None, den=None):
    """Tổng tiền trong sổ chi chung theo ngày và theo dự án (ngày địa phương lúc ghi, tính cả hai đầu khoảng).
    Dòng không đọc được hoặc thiếu trường tien / ngay bị bỏ và được đếm trong dòng đầu."""
    for ten, g in (("--tu", tu), ("--den", den)):
        if g:
            try:
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", g):
                    raise ValueError
                datetime.date.fromisoformat(g)
            except ValueError:
                raise LoiDeBai(f"{ten} phải có dạng YYYY-MM-DD, nhận '{g}'")
    if tu and den and tu > den:
        raise LoiDeBai(f"--tu {tu} sau --den {den}")
    dong, bo = [], 0
    if SO_CHI.exists():
        for d in SO_CHI.read_text(encoding="utf-8-sig").splitlines():
            if not d.strip():
                continue
            try:
                x = json.loads(d)
            except json.JSONDecodeError:
                x = None
            if not (isinstance(x, dict) and isinstance(x.get("tien"), (int, float)) and not isinstance(x.get("tien"), bool)
                    and isinstance(x.get("ngay"), str) and re.match(r"^\d{4}-\d{2}-\d{2}$", x["ngay"])):
                bo += 1
                continue
            if (not tu or x["ngay"] >= tu) and (not den or x["ngay"] <= den):
                dong.append(x)
    theo_ngay, theo_da = {}, {}
    for x in dong:
        da = str(x.get("duAn") or "?")
        theo_ngay[x["ngay"]] = theo_ngay.get(x["ngay"], 0.0) + x["tien"]
        theo_da[da] = theo_da.get(da, 0.0) + x["tien"]
    ra = [f"Sổ chi: {SO_CHI} · {len(dong)} dòng" + (f" · từ {tu}" if tu else "") + (f" · đến {den}" if den else "")
          + (f" · bỏ {bo} dòng hỏng hoặc thiếu trường" if bo else "")]
    ra += [f"  ngày {k}: {v:.6f} USD" for k, v in sorted(theo_ngay.items())]
    ra += [f"  dự án {k}: {v:.6f} USD" for k, v in sorted(theo_da.items())]
    ra.append(f"TỔNG: {sum(x['tien'] for x in dong):.6f} USD")
    return "\n".join(ra)


def main():
    """Key bị từ chối hoặc hết tín dụng ở bất kỳ lệnh gọi API nào (kể cả đếm token) đều ra mã 10 kèm lý do, không in traceback."""
    try:
        return _main()
    except Exception as e:  # noqa: BLE001
        if type(e).__name__ in ("AuthenticationError", "PermissionDeniedError"):
            print("CHUYEN_CLAUDE_CODE: " + LY_DO["khoa"])
            return 10
        if hasattr(e, "status_code") and la_loi_tien(e):
            print("CHUYEN_CLAUDE_CODE: " + LY_DO["tien"])
            return 10
        raise


def _main():
    ap = argparse.ArgumentParser(description="Công cụ lô dùng chung (Message Batches, giảm 50%, có trần tiền tự đặt hoặc ghi tay)")
    l = ap.add_subparsers(dest="lenh", required=True)
    for t in ("kiem-de-bai", "uoc-tinh", "tinh-trang", "ghep"):
        l.add_parser(t).add_argument("thu_muc")
    c = l.add_parser("chay")
    c.add_argument("thu_muc")
    c.add_argument("--tran", type=float, default=None, help="trần chi tiêu USD cho việc này (cộng dồn các lần chạy); bỏ trống thì tự đặt = trần lý thuyết x 1,2")
    c.add_argument("--co-lo", type=int, default=20, help="số việc tối đa mỗi lô (mặc định 20)")
    c.add_argument("--chac", action="store_true", help="ước tiền mỗi việc theo max_tokens (dè dặt hơn, gửi ít việc hơn mỗi lô)")
    c.add_argument("--gui-lai-bo-qua", action="store_true", help="gửi lại cả những việc đã bị loại mà đã mất tiền (mặc định không gửi lại)")
    a = l.add_parser("lay-lai")
    a.add_argument("thu_muc")
    a.add_argument("ma_lo")
    ct = l.add_parser("chi-tieu")
    ct.add_argument("--tu", help="từ ngày YYYY-MM-DD (tính cả ngày này)")
    ct.add_argument("--den", help="đến ngày YYYY-MM-DD (tính cả ngày này)")
    ns = ap.parse_args()
    if ns.lenh == "chi-tieu":
        try:
            print(chi_tieu(ns.tu, ns.den))
        except LoiDeBai as e:
            print("THAM SỐ LỖI: " + str(e))
            return 2
        return 0
    if ns.lenh == "chay" and ns.co_lo < 1:
        print("THAM SỐ LỖI: --co-lo phải từ 1 trở lên")
        return 2
    try:
        db = doc_de_bai(ns.thu_muc)
    except LoiDeBai as e:
        print("ĐỀ BÀI LỖI: " + str(e))
        return 2
    if ns.lenh == "kiem-de-bai":
        print(f"Đề bài hợp lệ: {db['ten']} · {len(db['viec'])} việc · {db['model']} · effort {db['effort']} · cache {db['cache']}"
              f" · {'có' if db['luoc_do'] else 'không có'} lược đồ · {'có' if db['kiem'] else 'không có'} kiem.py · dự án {db['du_an']}")
        return 0
    if ns.lenh == "tinh-trang":
        print(tinh_trang(db))
        return 0
    if ns.lenh == "ghep":
        print(f"Đã ghép {ghep(db)} kết quả -> {db['thu'] / 'ket-qua.jsonl'}, ket-qua.csv")
        return 0
    if ns.lenh == "uoc-tinh":
        mk = may_khach()
        if not mk:
            print("CHUYEN_CLAUDE_CODE: " + LY_DO["khoa"])
            return 10
        u = uoc_tinh(db, mk)
        print(json.dumps(u, ensure_ascii=False))
        print(f"{u['so_viec']} việc · phần dùng chung {u['token_chung']} token{'' if u['cache_duoc'] else ' (không cache: dưới ' + str(TOI_THIEU_CACHE) + ' token hoặc cache tắt)'} · riêng ~{u['token_rieng_tb']} token/việc"
              f" · dự kiến {u['du_kien_co_cache']} USD có cache, {u['du_kien_khong_cache']} USD không cache · trần lý thuyết {u['tran_ly_thuyet']} USD (đã giảm 50% lô)")
        return 0
    if ns.lenh == "lay-lai":
        mk = may_khach()
        if not mk:
            print("CHUYEN_CLAUDE_CODE: " + LY_DO["khoa"])
            return 10
        if not khoa_thu_muc(db["thu"]):
            print("CHUYEN_CLAUDE_CODE: " + LY_DO["dang"])
            return 10
        thu_lo(db, mk, ns.ma_lo, {v["id"]: v for v in db["viec"]}, set(), lay_lai=True)
        print(tinh_trang(db))
        return 0
    ly = chay(db, ns.tran, ns.co_lo, ns.chac, ns.gui_lai_bo_qua)
    print(tinh_trang(db))
    if ly:
        print(f"CHUYEN_CLAUDE_CODE: {ly}")
        return 10
    print("Xong hết.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
