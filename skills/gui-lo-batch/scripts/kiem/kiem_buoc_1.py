"""G5 bước 1 (0 USD): kiểm đề bài và ước tính. Đề bài đúng được nhận; đề bài sai báo rõ từng lỗi; ước tính (count_tokens qua API
giả) khớp tính tay theo bảng giá scripts/bang-gia.json; lời dặn < 512 token hoặc cache tắt thì không tính cache;
key lấy từ tệp key, không lấy ANTHROPIC_API_KEY."""
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # không tạo __pycache__ trong thư mục kỹ năng
sys.path.insert(0, str(Path(__file__).parent))
from chung import ApiLoGia, KEY_GIA, batDau, chay_lo, gia, tao_de_bai  # noqa: E402


def tay(d, n_viec, cache_duoc, cache="1h"):
    db = json.loads((d / "de-bai.json").read_text(encoding="utf-8"))
    chung = len((d / "he-thong.md").read_text(encoding="utf-8")) // 4
    if db.get("luoc_do"):
        chung += math.ceil(len(json.dumps(json.loads((d / "luoc-do.json").read_text(encoding="utf-8")), ensure_ascii=False)) / 3)
    viec = [json.loads(x) for x in (d / "viec.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    rieng = sum(len(v["noi_dung"]) // 4 for v in viec[:3]) / min(3, len(viec))
    g = gia(db["model"])
    ra = n_viec * db["ra_du_kien"] * g[4]
    khong = n_viec * (chung + rieng) * g[0]
    co = (chung * (g[2] if cache == "1h" else g[1]) + (n_viec - 1) * chung * g[3] + n_viec * rieng * g[0]) if cache_duoc else khong
    return {"co": round((co + ra) / 1e6 * 0.5, 6), "khong": round((khong + ra) / 1e6 * 0.5, 6), "tran": round((khong + n_viec * db["max_tokens"] * g[4]) / 1e6 * 0.5, 6), "chung": chung}


def main():
    K = batDau("G5-1", "Kiem G5 buoc 1 - de bai va uoc tinh")
    api = ApiLoGia()
    try:
        d = tao_de_bai(K["thu"])
        ma, ra = chay_lo(None, K["thu"], "kiem-de-bai", str(d))
        K["ket"]("G5-1a", "De bai dung: kiem-de-bai thoat 0, bao so viec, model, cache, luoc do", ma == 0 and "6 việc" in ra and "claude-haiku-5-5" in ra and "cache 1h" in ra and "có lược đồ" in ra,
                 f"ma {ma}; \"{ra.strip()[:160]}\"")

        sai = []
        for ten, sua in [("model-la", lambda p: p.update(model="gpt-4")), ("thieu-he-thong", lambda p: p.update(he_thong="khong-co.md")),
                         ("max-sai", lambda p: p.update(max_tokens=0)), ("cache-sai", lambda p: p.update(cache="2h"))]:
            dd = tao_de_bai(K["thu"], ten=ten)
            p = json.loads((dd / "de-bai.json").read_text(encoding="utf-8")); sua(p)
            (dd / "de-bai.json").write_text(json.dumps(p), encoding="utf-8")
            sai.append((ten, *chay_lo(None, K["thu"], "kiem-de-bai", str(dd))))
        dd = tao_de_bai(K["thu"], ten="luoc-hong"); (dd / "luoc-do.json").write_text("{hong", encoding="utf-8")
        sai.append(("luoc-hong", *chay_lo(None, K["thu"], "kiem-de-bai", str(dd))))
        dd = tao_de_bai(K["thu"], ten="id-trung"); (dd / "viec.jsonl").write_text('{"id":"a","noi_dung":"x"}\n{"id":"a","noi_dung":"y"}\n{"id":"b c","noi_dung":"z"}\n', encoding="utf-8")
        sai.append(("id-trung", *chay_lo(None, K["thu"], "kiem-de-bai", str(dd))))
        mong = {"model-la": "bảng giá", "thieu-he-thong": "lời dặn", "max-sai": "max_tokens", "cache-sai": "cache phải", "luoc-hong": "lược đồ", "id-trung": "id trùng"}
        dat = all(m == 2 and "ĐỀ BÀI LỖI" in r and mong[t] in r for t, m, r in sai) and "chỉ được chữ không dấu" in dict((t, r) for t, m, r in sai)["id-trung"]
        K["ket"]("G5-1b", "De bai sai (model la, thieu loi dan, max_tokens 0, cache 2h, luoc do hong, id trung / id co dau cach): thoat 2, bao ro tung loi", dat,
                 " | ".join(f"{t}: ma {m}, \"{r.strip()[:70]}\"" for t, m, r in sai))

        ma, ra = chay_lo(api, K["thu"], "uoc-tinh", str(d))
        u = json.loads(ra.splitlines()[0]) if ma == 0 else {}
        t = tay(d, 6, True)
        K["ket"]("G5-1c", "Uoc tinh (count_tokens API gia): du kien co cache, khong cache, tran ly thuyet khop tinh tay (bang gia chung, giam 50% lo)",
                 ma == 0 and u.get("token_chung") == t["chung"] and abs(u["du_kien_co_cache"] - t["co"]) < 1e-6 and abs(u["du_kien_khong_cache"] - t["khong"]) < 1e-6 and abs(u["tran_ly_thuyet"] - t["tran"]) < 1e-6 and u["cache_duoc"],
                 f"may: chung {u.get('token_chung')}, co cache {u.get('du_kien_co_cache')}, khong {u.get('du_kien_khong_cache')}, tran {u.get('tran_ly_thuyet')} | tay: chung {t['chung']}, {t['co']}, {t['khong']}, {t['tran']}")

        d2 = tao_de_bai(K["thu"], ten="ngan", he_thong="Tóm tắt ngắn.", luoc_do=False)
        ma2, ra2 = chay_lo(api, K["thu"], "uoc-tinh", str(d2))
        u2 = json.loads(ra2.splitlines()[0]) if ma2 == 0 else {}
        d3 = tao_de_bai(K["thu"], ten="tat-cache", cache="tat")
        ma3, ra3 = chay_lo(api, K["thu"], "uoc-tinh", str(d3))
        u3 = json.loads(ra3.splitlines()[0]) if ma3 == 0 else {}
        K["ket"]("G5-1d", "Loi dan < 512 token hoac cache tat: khong tinh cache (du kien co cache = khong cache), co bao ro",
                 u2.get("cache_duoc") is False and u2.get("du_kien_co_cache") == u2.get("du_kien_khong_cache") and "không cache" in ra2 and u3.get("cache_duoc") is False and u3.get("du_kien_co_cache") == u3.get("du_kien_khong_cache"),
                 f"loi dan ngan: chung {u2.get('token_chung')} token, cache_duoc {u2.get('cache_duoc')}; cache tat: cache_duoc {u3.get('cache_duoc')}")

        K["ket"]("G5-1e", "Key lay tu tep key (khong dung ANTHROPIC_API_KEY trong moi truong), dia chi API khong theo ANTHROPIC_BASE_URL",
                 api.key_thay == {KEY_GIA}, f"key API gia nhan: {sorted(api.key_thay)}")
    except Exception as e:  # noqa: BLE001
        import traceback
        K["ghi"]("LOI GIUA CHUNG: " + traceback.format_exc())
    finally:
        api.tat()
        K["tong"]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
