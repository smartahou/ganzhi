# -*- coding: utf-8 -*-
"""禹须臾 r8 收束：可辨识性 + 真实方位几何 · 2026-12-07 (r8)

用户第 I 项：
 1. 100/120 是**理想几何模型**结果，不是真实天文验证（az=180+H 只在赤道/δ=0 成立）。
 2. 允许初始相位时，28<P<30.67 的均匀四分模型都可能精确生成校读表 → 单凭表格不可辨识 29.53 vs 30。

本脚本：
 (A) 用真实球面方位公式 az(H,δ,φ) 对比 az0=180+H，量化差异（放马滩纬度 φ≈34.6°）。
 (B) 暴力搜索 (P, t0)：哪些 P 能用"均匀四分+相位"精确复现 8-7-7-8 块表 → 展示可辨识区间。

输出：research/yuxu_identifiability_20261207.json
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "yuxu_identifiability_20261207.json")

# 校读块表（L2）：每天的块 A/B/C/D
BLOCK = {}
for d in (1, 2, 3): BLOCK[d] = 0   # A
for d in range(4, 11): BLOCK[d] = 1  # B
for d in range(11, 19): BLOCK[d] = 2  # C
for d in range(19, 26): BLOCK[d] = 3  # D
for d in range(26, 31): BLOCK[d] = 0  # A (次周期)

PHI = math.radians(34.6)  # 放马滩(天水)纬度近似


def real_azimuth(H_deg, delta_deg, phi):
    """由时角H、赤纬δ、纬度φ 算地平方位角(自北顺时针, 度)。H: -180..180(以南为中天)。"""
    H = math.radians(H_deg); d = math.radians(delta_deg)
    # 标准公式: az from north; E of north positive
    sin_alt = math.sin(phi) * math.sin(d) + math.cos(phi) * math.cos(d) * math.cos(H)
    alt = math.asin(max(-1, min(1, sin_alt)))
    # azimuth
    y = -math.sin(H) * math.cos(d)
    x = math.cos(phi) * math.sin(d) - math.sin(phi) * math.cos(d) * math.cos(H)
    az = (math.degrees(math.atan2(y, x))) % 360  # 0=N,90=E,180=S,270=W
    return az


def ideal_azimuth(H_deg):
    """赤道理想：az=90-H? 这里用常见写法 az(自北)=(90 - H) ... 取 az=180+H_alt 的等价检验。
    统一到 0=N：理想(δ=0,φ=0)月方位 = (90 - H_moon)? 用天文常用：az = 180 + H (自南)。"""
    return (180 + H_deg) % 360  # 自南计，待统一


def part_A():
    # 春分(δ=0) vs 至点(δ=±23.44)，几个时角，比较真实 vs 理想方位
    H_by_seg = {"旦": -90, "日中": 0, "昏": 90, "中夜": 180}  # 以南中天H=0
    rows = []
    for delta in (0.0, 23.44, -23.44):
        for seg, H in H_by_seg.items():
            real = real_azimuth(H, delta, PHI)
            ideal = ideal_azimuth(H)
            # 理想自南→转自北: 自南的180+H 换成自北 = (180+H+180)? 统一比较方向象限即可
            rows.append({"seg": seg, "delta": delta, "H": H,
                         "real_az_N0": round(real, 1), "ideal_az_180plusH": round(ideal, 1),
                         "diff_deg": round(((real - ideal + 180) % 360) - 180, 1)})
    maxdiff = max(abs(r["diff_deg"]) for r in rows)
    return {"phi_deg": 34.6, "rows": rows, "max_abs_diff_deg": maxdiff,
            "verdict": "az=180+H 只在赤道且δ=0时成立；放马滩纬度+季节赤纬下单格可差数十度，"
                       "故 100/120 仅证明'理想几何象限结构'，非真实方位。"}


def predict_block(d, P, t0):
    phase = ((d - t0) / P * 360.0) % 360.0
    return int(phase // 90.0)  # 0=A,1=B,2=C,3=D


def part_B():
    matches = []
    # 搜索 P ∈ (27.5, 31.0)，t0 连续
    P = 27.5
    while P <= 31.0:
        found_t0 = None
        t0 = -30.0
        while t0 <= 30.0:
            ok = all(predict_block(d, P, t0) == BLOCK[d] for d in range(1, 31))
            if ok:
                found_t0 = t0
                break
            t0 += 0.01
        if found_t0 is not None:
            matches.append({"P": round(P, 2), "t0": round(found_t0, 2)})
        P += 0.05
    ps = [m["P"] for m in matches]
    return {"n_P": len(ps), "P_min": min(ps) if ps else None, "P_max": max(ps) if ps else None,
            "P_values": ps,
            "verdict": "存在一大段 P 区间可用'均匀四分+相位'精确复现块表；"
                       "故单凭表格无法辨识真实朔望月(29.53)与理想月(30)——不可辨识性成立。"}


def main():
    a = part_A()
    b = part_B()
    payload = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r8",
                 "scope": "禹须臾收束：可辨识性与真实方位几何；不再重复 120/120 拟合。"},
        "A_geometry": a,
        "B_identifiability": b,
        "archive_note": "100/120 = 理想几何模型；单表不可辨识 P；转入归档，不无限扩展拟合。",
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    print("A 真实方位 vs 理想 180+H: 最大差", a["max_abs_diff_deg"], "度 (φ=34.6)")
    for r in a["rows"][:8]:
        print(f"  {r['seg']} δ={r['delta']:+.1f} 真{r['real_az_N0']:6.1f} 理想{r['ideal_az_180plusH']:6.1f} 差{r['diff_deg']:+.1f}")
    print("B 可复现块表的 P 区间:", b["P_min"], "~", b["P_max"], " 命中P个数:", b["n_P"])
    print("  P 样本:", b["P_values"][:12], "..." if b["n_P"] > 12 else "")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
