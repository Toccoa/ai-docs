#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
译后校验：把「原文存档」与「中文译文」做机器比对。

用法：
    python3 scripts/verify-translation.py <原文.md> <译文.md>
    python3 scripts/verify-translation.py --date 2026-12-02        # 校验某天全部
    python3 scripts/verify-translation.py --date 2026-12-02 --json

它检查七件事（前四项致命，后三项告警）：

  致命 · 代码围栏未闭合 / 出现连续花括号（会让 VitePress 构建失败）
  致命 · 百分比在译文中缺失（数字被抹掉是最常见的翻译事故）
  致命 · 百分比在译文中凭空多出（更危险：读者会当成原文结论）
  致命 · 原文链接在译文中全部消失
  告警 · 整数缺失比例过高（精译可以略去部分，但不能丢掉主体）
  告警 · 译文过短（疑似用摘要冒充翻译）
  告警 · 代码块未逐字保留

退出码：0 = 通过（可能有告警）；1 = 有致命问题。
"""

import argparse
import json
import os
import re
import sys
from collections import Counter

FENCE = re.compile(r"^\s*```")
URL = re.compile(r"https?://[^\s\)\]<>\"'，。；]+")
# 百分比：英文原文常写 pp / percentage points，中文译文常写「个百分点」或「X.X 点」
PCT_SRC = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|percent\b|percentage\s+points?|pp\b)", re.I)
PCT_DST = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|％|个百分点|(?<=\d\.\d)\s*点)")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
CJK = re.compile(r"[\u4e00-\u9fff]")

SKIP_LINE = re.compile(
    r"^(>\s*\*\*原文|\|.*\|$|#|!\[|\s*[-*]\s*\*\*来源|\s*说明：)"
)


def split_blocks(text: str):
    """返回 (正文行, 代码块列表)。代码块逐字保留，正文行去掉围栏与行内代码。"""
    lines, blocks, cur, in_code = [], [], [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            if in_code:
                blocks.append("\n".join(cur))
                cur = []
            in_code = not in_code
            continue
        if in_code:
            cur.append(line)
        else:
            lines.append(line)
    if cur:
        blocks.append("\n".join(cur))
    return lines, blocks, in_code


def prose(lines):
    """去掉 markdown 表格分隔行、标题锚点等噪声，只留可读正文。"""
    out = []
    for ln in lines:
        if re.match(r"^\s*\|?[\s\-:|]+\|?\s*$", ln):
            continue
        if ln.startswith("#"):
            continue
        out.append(re.sub(r"`[^`]*`", "", ln))
    return "\n".join(out)


def norm(n: str) -> str:
    return n.replace(",", "").replace(" ", "")


def all_numbers(text: str):
    """正文里的全部数字 token（去掉千分位）。"""
    return {norm(m.group(0)) for m in NUM.finditer(text)}


def pct_numbers(text: str, chinese: bool = False):
    pat = PCT_DST if chinese else PCT_SRC
    return {norm(m.group(1)) for m in pat.finditer(text)}


def check(src_path: str, dst_path: str):
    src = open(src_path, encoding="utf-8").read()
    dst = open(dst_path, encoding="utf-8").read()
    s_lines, s_blocks, _ = split_blocks(src)
    d_lines, d_blocks, d_open = split_blocks(dst)
    s_text, d_text = prose(s_lines), prose(d_lines)

    def safe_float(x):
        try:
            return float(x)
        except ValueError:
            return 0.0

    res = {"原文": os.path.basename(src_path), "译文": os.path.basename(dst_path)}
    critical, warn = [], []

    # 1. 构建安全
    if d_open:
        critical.append("代码围栏未闭合（译文）")
    if "{{" in dst:
        critical.append("译文出现连续花括号，会破坏 VitePress 构建")

    # 2. 数字：先看「有没有丢」，再看「有没有编」
    s_all, d_all = all_numbers(s_text), all_numbers(d_text)
    s_pct, d_pct = pct_numbers(s_text), pct_numbers(d_text, chinese=True)

    lost = sorted(s_all - d_all, key=safe_float)
    if lost:
        # 只把「原文标了百分号/pp、译文连数字都没有」的当作致命
        lost_pct = [x for x in lost if x in s_pct]
        if lost_pct:
            critical.append(f"百分比数字整体缺失 {len(lost_pct)} 个：{', '.join(lost_pct[:12])}")
        rest = [x for x in lost if x not in lost_pct]
        if rest:
            warn.append(f"数字缺失 {len(rest)} 个（占原文 {len(rest)/max(len(s_all),1):.0%}）：{', '.join(rest[:12])}")

    # 译文里带 % 的数字，若原文根本不存在这个数，属于编造信号
    invented = sorted((d_pct - s_all), key=safe_float)
    if invented:
        critical.append(f"译文出现原文没有的百分比：{', '.join(invented[:12])}")

    # 单位丢失：原文是 pp/%，译文只写了裸数字（可接受，但要记一笔）
    unit_lost = sorted(s_pct - d_pct, key=safe_float)
    if unit_lost:
        warn.append(f"{len(unit_lost)} 个百分比被写成裸数字（单位丢失），前几个：{', '.join(unit_lost[:8])}")

    # 3. 链接
    su = set(URL.findall(src))
    du = set(URL.findall(dst))
    if su and not (su & du):
        critical.append("原文链接在译文中一个都没有")

    # 4. 整数覆盖
    si, di = s_all, d_all
    if si:
        cover = len(si & di) / len(si)
        if cover < 0.55:
            warn.append(f"整数覆盖率仅 {cover:.0%}（{len(si & di)}/{len(si)}），确认是否精译过狠")
        res["整数覆盖率"] = round(cover, 3)

    # 5. 长度
    s_words = len(re.findall(r"[A-Za-z]+", s_text))
    d_cjk = len(CJK.findall(d_text))
    if s_words >= 400:
        ratio = d_cjk / s_words
        res["译文汉字/原文词"] = round(ratio, 2)
        if ratio < 0.35:
            warn.append(f"长度比 {ratio:.2f} 偏低（<0.35），疑似摘要冒充翻译")

    # 6. 代码块
    if s_blocks:
        same = sum(1 for b in s_blocks if b.strip() in dst)
        res["代码块"] = f"{same}/{len(s_blocks)}"
        if same < len(s_blocks):
            warn.append(f"代码块未逐字保留：{same}/{len(s_blocks)}")

    # 7. 标题覆盖
    s_h = len(re.findall(r"^#{1,4} ", src, re.M))
    d_h = len(re.findall(r"^#{1,4} ", dst, re.M))
    res["标题数"] = f"{d_h}/{s_h}"

    res["致命"], res["告警"] = critical, warn
    res["ok"] = not critical
    return res


def pairs_for(date: str):
    base = os.path.join("content", "提示词工程", "03-前沿文章", date)
    src_dir = os.path.join(base, "原文")
    if not os.path.isdir(src_dir):
        sys.exit(f"找不到 {src_dir}")
    out = []
    for name in sorted(os.listdir(src_dir)):
        if not name.endswith(".md"):
            continue
        out.append((os.path.join(src_dir, name), os.path.join(base, name)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?")
    ap.add_argument("dst", nargs="?")
    ap.add_argument("--date")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.date:
        items = [p for p in pairs_for(args.date) if os.path.exists(p[1])]
    elif args.src and args.dst:
        items = [(args.src, args.dst)]
    else:
        ap.error("需要 <原文> <译文>，或 --date YYYY-MM-DD")

    results = [check(s, d) for s, d in items]
    bad = [r for r in results if not r["ok"]]

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            flag = "✖" if not r["ok"] else ("!" if r["告警"] else "✓")
            print(f"{flag} {r['译文']}  "
                  f"整数覆盖={r.get('整数覆盖率','-')}  长度比={r.get('译文汉字/原文词','-')}  "
                  f"代码块={r.get('代码块','-')}  标题={r['标题数']}")
            for c in r["致命"]:
                print(f"    致命: {c}")
            for w in r["告警"]:
                print(f"    告警: {w}")
        print(f"\n汇总：{len(results)} 篇，通过 {len(results)-len(bad)}，致命 {len(bad)}")

    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
