#!/bin/bash
# 撤稿回查：逐条抓 arXiv abs 页，查 Withdrawn / Retracted 标记，输出 TSV。
# 用法: bash scripts/retraction-check.sh 2401.18059 2401.15884 ...
# 输出: <arxiv-id>\t<http-code>\t<flag|clean>\t<title>
# 边界: 只查 abs 页字面标记，查不出期刊层面的 retraction notice / 静默改版。
for id in "$@"; do
  f=$(mktemp)
  code=$(curl -s -L --max-time 40 -A "Mozilla/5.0" -o "$f" -w '%{http_code}' "https://arxiv.org/abs/$id")
  flag=$(grep -ioE 'withdrawn|retracted|retraction' "$f" | sort -u | tr '\n' ',' | sed 's/,$//')
  title=$(grep -o '<title>[^<]*' "$f" | head -1 | sed 's/<title>//;s/^\[[0-9.]*\] //')
  printf '%s\t%s\t%s\t%s\n' "$id" "$code" "${flag:-clean}" "$title"
  rm -f "$f"
done
