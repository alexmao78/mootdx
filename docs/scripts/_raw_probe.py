# -*- coding: utf-8 -*-
"""裸字节探针：直接看 TDX 服务器对 count/quotes/bars/index_bars/minute 的真实返回字节。"""
import struct
from pytdx.hq import TdxHq_API
from pytdx.parser.get_security_count import GetSecurityCountCmd
from pytdx.parser.get_security_quotes import GetSecurityQuotesCmd
from pytdx.parser.get_security_bars import GetSecurityBarsCmd
from pytdx.parser.get_index_bars import GetIndexBarsCmd
from pytdx.parser.get_minute_time_data import GetMinuteTimeData

SERVERS = [
    ("124.70.199.56", 7709),
    ("119.97.185.59", 7709),
    ("218.106.92.183", 7709),
    ("115.238.90.165", 7709),
    ("119.147.212.81", 7709),
    ("121.14.104.70", 7709),
]


def raw_send(api, cmd_cls, *args):
    """用 RawParser 发送原始包，返回解压后的 body 字节（或 None）。"""
    cmd = cmd_cls(client=api.client)
    cmd.setParams(*args)
    pkg = bytes(cmd.send_pkg)
    body = api.send_raw_pkg(pkg)
    return body


def dump(body, label):
    if body is None:
        print(f"  {label}: None")
        return
    line = f"  {label}: len={len(body)} head={body[:12].hex()}"
    if len(body) >= 3 and body[0] == 0xB1 and body[1] == 0xCB:
        line += f" | b1cb count={struct.unpack('<b', body[2:3])[0]}"
    elif len(body) >= 2:
        line += f" | head16={struct.unpack('<H', body[:2])[0]}"
    print(line)
    if len(body) <= 48:
        print(f"    full: {body.hex()}")


def main():
    for ip, port in SERVERS:
        print(f"===== {ip}:{port} =====")
        api = TdxHq_API()
        try:
            api.connect(ip, port)
        except Exception as e:
            print("  connect FAIL:", type(e).__name__, e)
            continue
        try:
            dump(raw_send(api, GetSecurityCountCmd, 1), "count")
            dump(raw_send(api, GetSecurityQuotesCmd, [(1, "601003")]), "quotes")
            dump(raw_send(api, GetSecurityBarsCmd, 9, 1, "601003", 0, 10), "bars")
            dump(raw_send(api, GetIndexBarsCmd, 9, 1, "000001", 0, 10), "idx_bars")
            dump(raw_send(api, GetMinuteTimeData, 1, "601003"), "minute")
        except Exception as e:
            print("  FAIL:", type(e).__name__, e)
        finally:
            try:
                api.disconnect()
            except Exception:
                pass


main()
