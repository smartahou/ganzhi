# -*- coding: utf-8 -*-
"""DGG 算子群论核查 · 2026-12-16
验证用户点名的五处订正：
  1 六合=反射(非平移)；月将加时=平移；二者共轭下保持类型
  2 伏吟=恒等(全域不动)；反吟=二阶(零不动点)——不能笼统称“不动点现象”
  3 Z8(八宫/转盘)有二阶平移; Z9(九宫/飞盘)无二阶平移, 但对宫=反射(1不动点=中)
  4 不同输出域不等于无函数关系(构造跨域函数示例)
  5 同生成式≠同含义(示例:同一 b→1-b 公式在年/月/日不同锚点)
仅做结构事实核对, 不作吉凶。
"""
from itertools import product

def compose(f, g, n):      # (f∘g)(x)=f(g(x))
    return tuple(f[g[x]] for x in range(n))
def ident(n): return tuple(range(n))
def fixed(f): return [x for x in range(len(f)) if f[x]==x]
def order(f):
    n=len(f); e=ident(n); p=f; k=1
    while p!=e:
        p=compose(f,p,n); k+=1
        if k>1000: return None
    return k
def is_translation(f):     # f(x)=x+k ?
    n=len(f); k=(f[0]-0)%n
    return all((x+k)%n==f[x] for x in range(n))
def reflect_axis(c,n):     # f(x)=c-x
    return tuple((c-x)%n for x in range(n))
def transl(k,n): return tuple((x+k)%n for x in range(n))

print("=== 1. 六合 vs 月将加时 (n=12) ===")
n=12
T1=transl(1,n)
LiouHe=reflect_axis(1,n)          # b -> 1-b
print("月将加时 T1 是平移:", is_translation(T1), " 阶:", order(T1), " 不动点:", len(fixed(T1)))
print("六合 b->1-b 是平移:", is_translation(LiouHe), " 阶:", order(LiouHe), " 不动点:", len(fixed(LiouHe)))
print("六合 = T1 ∘ ρ(ρ:x->-x) ? ", compose(T1, reflect_axis(0,n), n)==LiouHe)
# 是否任何平移能等于六合?
cats={k for k in range(n) if transl(k,n)==LiouHe}
print("等于六合的平移 k:", cats, "(空集=不是任何平移特例)")
# 共轭: 用平移 T_k 共轭六合 -> 仍是反射型(非平移)?
conj=compose(transl(5,n), compose(LiouHe, transl(7,n), n), n)  # T5∘R∘T7
print("T5∘R∘T7 是平移:", is_translation(conj), " 阶:", order(conj), " 不动点:", len(fixed(conj)), "(共轭后仍是0不动点二阶)")

print("\n=== 2. 伏吟/反吟 (n=12) ===")
for name,d in [("伏吟(d=0) T0",0),("反吟(d=6) T6",6)]:
    f=transl(d,n)
    print(f"{name}: 阶={order(f)} 不动点={len(fixed(f))} 恒等={f==ident(n)}")

print("\n=== 3. 八宫环 Z8 vs 九宫 Z9 ===")
for N in (8,9):
    inv2=[k for k in range(N) if order(transl(k,N))==2]
    print(f"Z{N} 平移中二阶非平凡的 k={inv2}", 
          "; 全部平移阶:", {k:order(transl(k,N)) for k in range(N) if k})
# 九宫对宫反射(洛书1..9, 中心5; 用0..8索引, 反射 x->(8- x)? 以0为1) 
# 洛书序: 1 2 3 /4 5 6/ 7 8 9  对宫 1<->9,2<->8,3<->7,4<->6,5->5  -> 索引(i=x-1) f: i -> (8-i) 0-based? x->10-x on 1..9
n9=9
refl=tuple(( (10-(x+1)) -1 )%9 for x in range(9))  # x(0..8)->value(1..9)->10-v->index -> %9 wrap
# 更直接: 在索引0..8, 对宫 f(i)=(8-i)%9? 测: i=0(1)->8(9)✓; i=4(5)->4(5)✓
refl=tuple((8-x)%9 for x in range(9))
print("九宫对宫 f(i)=(8-i)mod9: 阶=",order(refl)," 不动点索引=",fixed(refl),"(=中宫)")
print("Z9 平移无二阶非平凡 ⇒ 飞盘‘反吟’必是反射(1不动点), 与Z8的平移反吟(0不动点)类型不同")

print("\n=== 4. 不同输出域≠无函数关系 ===")
# 六壬: 空亡域Z12 ∘ 三传域Z12^3; 但空亡=日干旬函数, 三传也依赖日干支 → 存在跨域函数依赖
def kongwang(n):
    start=(n//10)*10
    used={(start+i)%12 for i in range(10)}
    return frozenset(b for b in range(12) if b not in used)
# 三传初传(简例:贼克唯一)与空亡都由n决定 → 不是独立
# 证明: 给定n,空亡与初传皆定; 但"域不同"不妨碍 初传→空亡 甚至 空亡→部分初传 的函数关系
doms_differ = "输出去:空亡⊂Z12, 三传∈Z12^3, 课体∈离散标号"
print(doms_differ, "→ 三者均为日干支n的函数, 存在函数关系(如空亡=f(旬)),域不同不构成独立证据")

print("\n=== 5. 同生成式≠同含义 ===")
# b->1-b 同时可作 月建六合/年支岁合/日支... 但对象(年/月/日)、宜忌、作用不同
print("公式 b->1-b 在(年支),(月建),(日支)三种锚点下生成‘六合’名义对象;")
print("对象基准不同(岁/月/日)、所宜所忌不同 ⇒ 同式不可径合并为同一神煞效力")
