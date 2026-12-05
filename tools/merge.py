# -*- coding: utf-8 -*-
"""合并《从零构建 AI 代码生成器》全部分篇为全书 Markdown。"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PARTS = BASE / "分篇"
OUT = BASE / "从零构建AI代码生成器-全书.md"

ORDER = [
    "part0-序言.md",
    "part1.md",
    "part2.md",
    "part3.md",
    "part4.md",
    "part5.md",
    "part6.md",
    "part7-附录.md",
]

chunks = []
for name in ORDER:
    p = PARTS / name
    text = p.read_text(encoding="utf-8").rstrip()
    # 去掉分篇里的一次性顶层书名（序言已有），避免重复 H1
    if name != "part0-序言.md":
        text = re.sub(r"^# 从零构建 AI 代码生成器\s*\n+", "", text)
    chunks.append(text)

full = "\n\n---\n\n".join(chunks) + "\n"
OUT.write_text(full, encoding="utf-8")

# 统计
total = len(full)
cn = len(re.findall(r"[\u4e00-\u9fff]", full))
chapters = len(re.findall(r"^### 第 \d+ 章", full, re.M))
parts = len(re.findall(r"^## 第[一二三四五六七八九十]+部分", full, re.M))
appendix = len(re.findall(r"^## 附录 [A-F]", full, re.M))
lines = len(full.splitlines())

print(f"输出: {OUT}")
print(f"总字符: {total:,}  中文字符: {cn:,}  行数: {lines}")
print(f"部分: {parts}  章: {chapters}  附录: {appendix}")
