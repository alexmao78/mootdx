"""遍历 mootdx config.json 的全部 HQ 服务器，用 pytdx 实测 quotes/bars，找可用节点。"""
import json

CONFIG = r"C:\Users\ALJLC\.mootdx\config.json"
with open(CONFIG, encoding="utf-8") as f:
    cfg = json.load(f)

hq_list = cfg["SERVER"]["HQ"]
print("HQ servers:", len(hq_list))
for row in hq_list:
    print(" ", row)

from pytdx.hq import TdxHq_API

ok = []
for row in hq_list:
    name, ip, port = row[0], row[1], row[2]
    label = f"{name} {ip}:{port}"
    api = TdxHq_API()
    result = "?"
    try:
        api.connect(ip, port, time_out=6)
        try:
            cnt = api.get_security_count(1)
        except Exception as e:
            cnt = f"cntFAIL:{type(e).__name__}"
        try:
            q = api.get_security_quotes([(1, "601003")])
            qok = bool(q) and q[0].get("price", 0) > 0
        except Exception as e:
            q, qok = f"qFAIL:{type(e).__name__}", False
        try:
            b = api.get_security_bars(9, 1, "601003", 0, 3)
            bok = bool(b)
        except Exception as e:
            b, bok = f"bFAIL:{type(e).__name__}", False
        if qok and bok:
            result = f"GOOD count={cnt} price={q[0]['price']} bars={len(b)}"
            ok.append((ip, port, name))
        else:
            detail = f"count={cnt} quotes={'OK' if qok else q} bars={'OK' if bok else b}"
            result = "BAD " + detail
        price = q[0].get("price") if qok else None
        print(f"{label:38s} -> {result}")
    except Exception as e:
        print(f"{label:38s} -> CONNECT FAIL {type(e).__name__} {e}")
    finally:
        try:
            api.disconnect()
        except Exception:
            pass

print("\nGOOD servers:", ok)
