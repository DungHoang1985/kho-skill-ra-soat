"""Dùng chung cho phép kiểm công cụ lô (0 USD): API lô giả (count_tokens, tạo lô, hỏi lô, trả kết quả JSONL), dựng đề bài mẫu,
chạy lo.py như người dùng (tiến trình con), ghi nhật ký Đạt/Không đạt vào thư mục tạm của máy (hoặc KIEM_KQ_DIR);
không ghi gì vào thư mục kỹ năng.

API giả tính token theo quy ước để phép kiểm tự tính tay được:
  token phần dùng chung = len(chữ lời dặn hệ thống) // 4; token phần riêng = tổng len(chữ trong messages) // 4.
  Lô: yêu cầu đầu tiên có cache_control (và phần chung >= 512) ghi cache, các yêu cầu sau đọc cache; ra = RA token.
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng (bản gốc nằm trong kho)
GOC = Path(__file__).resolve().parents[1]  # thư mục scripts của kỹ năng
LO = GOC / "lo.py"
KEY_GIA = "khoa-gia-kiem-g5-0000"
RA = 300
BANG = json.loads((GOC / "bang-gia.json").read_text(encoding="utf-8"))


def gia(model):
    import re
    for x in BANG["model"]:
        if re.search(x["mau"], model):
            return x["gia"]


class ApiLoGia:
    def __init__(self):
        self.lo, self.yeu_cau, self.key_thay, self.che_do = {}, [], set(), {}
        self.cache = set()
        self.dem = 0
        api = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _tra(self, ma, obj, kieu="application/json"):
                b = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
                self.send_response(ma)
                self.send_header("content-type", kieu)
                self.send_header("content-length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def do_POST(self):
                n = int(self.headers.get("content-length") or 0)
                body = json.loads(self.rfile.read(n) or b"{}")
                api.key_thay.add(self.headers.get("x-api-key") or (self.headers.get("authorization") or "").removeprefix("Bearer "))  # SDK 2.x gui key qua Bearer
                if self.path == "/__che-do":
                    api.che_do = body
                    return self._tra(200, {})
                if api.che_do.get("key_sai") and self.path.startswith("/v1/messages"):  # API thật từ chối key sai ở mọi đường, kể cả đếm token
                    return self._tra(401, {"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}})
                if self.path.startswith("/v1/messages/count_tokens"):
                    return self._tra(200, {"input_tokens": api.token_chung(body) + api.token_rieng(body)})
                if self.path.startswith("/v1/messages/batches"):
                    if api.che_do.get("het_tien"):
                        return self._tra(400, {"type": "error", "error": {"type": "invalid_request_error", "message": "Your credit balance is too low to access the Anthropic API."}})
                    if api.che_do.get("key_sai"):
                        return self._tra(401, {"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}})
                    api.dem += 1
                    ma = f"msgbatch_gia_{api.dem:03d}"
                    api.lo[ma] = {"yc": body["requests"], "hoi": 0}
                    for r in body["requests"]:
                        api.yeu_cau.append({"lo": ma, "id": r["custom_id"], "params": r["params"]})
                    return self._tra(200, api.vo_lo(ma))
                return self._tra(404, {"type": "error", "error": {"type": "not_found_error", "message": self.path}})

            def do_GET(self):
                api.key_thay.add(self.headers.get("x-api-key") or (self.headers.get("authorization") or "").removeprefix("Bearer "))  # SDK 2.x gui key qua Bearer
                p = self.path.split("?")[0].rstrip("/").split("/")
                if len(p) >= 5 and p[3] == "batches":
                    ma = p[4]
                    if ma not in api.lo:
                        return self._tra(404, {"type": "error", "error": {"type": "not_found_error", "message": ma}})
                    if len(p) == 6 and p[5] == "results":
                        return self._tra(200, api.ket_qua(ma), "application/binary")
                    api.lo[ma]["hoi"] += 1
                    return self._tra(200, api.vo_lo(ma))
                return self._tra(404, {"type": "error", "error": {"type": "not_found_error", "message": self.path}})

        self.sv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.cong = self.sv.server_address[1]
        threading.Thread(target=self.sv.serve_forever, daemon=True).start()

    def url(self):
        return f"http://127.0.0.1:{self.cong}"

    @staticmethod
    def chu_he_thong(body):
        s = body.get("system") or ""
        return s if isinstance(s, str) else "".join(b.get("text", "") for b in s)

    def token_chung(self, body):
        return len(self.chu_he_thong(body)) // 4

    @staticmethod
    def token_rieng(body):
        n = 0
        for m in body.get("messages", []):
            c = m["content"]
            n += len(c) if isinstance(c, str) else sum(len(b.get("text", "")) for b in c)
        return n // 4

    def vo_lo(self, ma):
        x = self.lo[ma]
        xong = x["hoi"] >= 1 and not self.che_do.get("cho_mai")  # cho_mai: lo khong bao gio xong (kiem ngat giua chung)
        so = len(x["yc"])
        nay = datetime.datetime.now(datetime.timezone.utc).isoformat()
        return {"id": ma, "type": "message_batch", "processing_status": "ended" if xong else "in_progress",
                "request_counts": {"processing": 0 if xong else so, "succeeded": so if xong else 0, "errored": 0, "canceled": 0, "expired": 0},
                "created_at": nay, "expires_at": nay, "ended_at": nay if xong else None, "archived_at": None, "cancel_initiated_at": None,
                "results_url": f"{self.url()}/v1/messages/batches/{ma}/results" if xong else None}

    def ket_qua(self, ma):
        dong = []
        for r in self.lo[ma]["yc"]:
            p, i = r["params"], r["custom_id"]
            chung, rieng = self.token_chung(p), self.token_rieng(p)
            cc = next((b.get("cache_control") for b in (p.get("system") or []) if isinstance(b, dict) and b.get("cache_control")), None)
            u = {"input_tokens": rieng, "output_tokens": RA, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0,
                 "cache_creation": {"ephemeral_1h_input_tokens": 0, "ephemeral_5m_input_tokens": 0}}
            if cc and chung >= 512:
                khoa = (p["model"], self.chu_he_thong(p))
                if khoa in self.cache:
                    u["cache_read_input_tokens"] = chung
                else:
                    self.cache.add(khoa)
                    u["cache_creation_input_tokens"] = chung
                    u["cache_creation"]["ephemeral_1h_input_tokens" if cc.get("ttl") == "1h" else "ephemeral_5m_input_tokens"] = chung
            else:
                u["input_tokens"] += chung
            stop = "end_turn"
            if i in self.che_do.get("max_tokens_ids", []):
                stop = "max_tokens"
            if (p.get("output_config") or {}).get("format"):
                chu = "{khong-phai-json" if i in self.che_do.get("sai_ids", []) else json.dumps({"id": i, "tom_tat": "TOM-TAT-" + i}, ensure_ascii=False)
            else:
                chu = "KQ-" + i
            if i in self.che_do.get("loi_ids", []):
                res = {"type": "errored", "error": {"type": "error", "error": {"type": "api_error", "message": "Internal server error"}}}
            else:
                res = {"type": "succeeded", "message": {"id": "msg_" + i, "type": "message", "role": "assistant", "model": p["model"],
                                                        "content": [{"type": "text", "text": chu}], "stop_reason": stop, "stop_sequence": None, "usage": u}}
            dong.append(json.dumps({"custom_id": i, "result": res}))
        return ("\n".join(dong) + "\n").encode()

    def tat(self):
        self.sv.shutdown()


def batDau(ma, tieu_de, mo_ta='0 USD, API lo gia'):
    d0 = datetime.datetime.now()
    stamp = d0.strftime("%Y%m%d-%H%M%S")
    kq = Path(os.environ.get("KIEM_KQ_DIR") or Path(tempfile.gettempdir()) / "kiem-gui-lo-batch")
    thu = kq / f"kiem-{ma.lower()}-{stamp}"
    thu.mkdir(parents=True, exist_ok=True)
    log = kq / f"{ma}_{stamp}.txt"
    dong, KQ = [], []

    def ghi(s):
        dong.append(s)
        print(s, flush=True)
        log.write_text("\r\n".join(dong) + "\r\n", encoding="utf-8")

    def ket(m, ten, dat, chi_tiet):
        KQ.append(bool(dat))
        ghi(f"{m} {'DAT' if dat else 'KHONG DAT'} - {ten}\n    {chi_tiet}")

    def tong():
        ghi(f"\nTONG: {sum(KQ)}/{len(KQ)} DAT. Nhat ky: {log}")

    ghi(f"{tieu_de} ({mo_ta}) - {d0.strftime('%H:%M:%S %d/%m/%Y')}; cong cu: {LO}")
    return {"thu": thu, "ghi": ghi, "ket": ket, "tong": tong, "log": log}


def tao_de_bai(thu, ten="viec-thu", model="claude-haiku-5-5", so_viec=6, he_thong=None, luoc_do=True, cache="1h", ra_du_kien=RA, max_tokens=2000, kiem_py=None):
    """Dựng <thu>/du-an/lo/<ten>/ với de-bai.json, viec.jsonl, lời dặn (mặc định 3.000 ký tự = 750 token > 512)."""
    d = Path(thu) / "du-an" / "lo" / ten
    d.mkdir(parents=True, exist_ok=True)
    (d / "he-thong.md").write_text(he_thong if he_thong is not None else ("Bạn tóm tắt văn bản. " * 150)[:3000], encoding="utf-8")
    db = {"model": model, "effort": "low", "max_tokens": max_tokens, "he_thong": "he-thong.md", "ra_du_kien": ra_du_kien, "cache": cache}
    if luoc_do:
        (d / "luoc-do.json").write_text(json.dumps({"type": "object", "properties": {"id": {"type": "string"}, "tom_tat": {"type": "string"}},
                                                     "required": ["id", "tom_tat"], "additionalProperties": False}), encoding="utf-8")
        db["luoc_do"] = "luoc-do.json"
    (d / "de-bai.json").write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "viec.jsonl").write_text("".join(json.dumps({"id": f"v{i:02d}", "noi_dung": f"Văn bản số {i}: " + "nội dung mẫu " * 20}, ensure_ascii=False) + "\n"
                                          for i in range(1, so_viec + 1)), encoding="utf-8")
    if kiem_py:
        (d / "kiem.py").write_text(kiem_py, encoding="utf-8")
    return d


def chay_lo(api, thu, *tham, so_chi=None, key=KEY_GIA, them_env=None):
    """Chạy lo.py như người dùng. Trả (mã thoát, chữ in ra)."""
    kf = Path(thu) / "Key-gia.txt"
    kf.write_text(key, encoding="utf-8")
    env = {**os.environ, "LO_DIA_CHI_GIA": api.url() if api else "", "LO_FILE_KEY": str(kf), "LO_SO_CHI": str(so_chi or Path(thu) / "so-chi.jsonl"),
           "LO_CHO_GIAY": "0.2", "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1", "ANTHROPIC_API_KEY": "sk-ant-KHONG-DUOC-DUNG", "ANTHROPIC_BASE_URL": "http://127.0.0.1:9"}
    env.update(them_env or {})
    r = subprocess.run([sys.executable, str(LO), *tham], capture_output=True, text=True, encoding="utf-8", env=env, timeout=300)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def doc_jsonl(p):
    p = Path(p)
    return [json.loads(d) for d in p.read_text(encoding="utf-8").splitlines() if d.strip()] if p.exists() else []
