#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pinned extraction of the four Judgment-2/3 prophecy paragraphs.

Two-path reconciliation: workbuddy-pdf `-f md` and `-f txt` are both normalized
to whitespace-free form; each target paragraph must occur exactly once in both.
The script then writes `sources/<FAL-id>.txt` as the canonical anchor text.

Honest boundary: md/txt are two output formats of the same extraction engine,
not two independent PDF engines. The two-path check catches format loss, not
engine-level misreading.
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = [
    ("FAL-0005", "AI判词2.pdf", "J2.md", "J2.txt",
     "预言一：在公开代理任务流上，判词长度与争议率的秩相关系数为负，且绝对值超过 0.3，观测窗口为 2026 年第四季度至 2027 年第二季度。"),
    ("FAL-0006", "AI判词2.pdf", "J2.md", "J2.txt",
     "预言二：2027 年底前，带机器可检判词的开放式任务占开放协议任务流的比例落在百分之五至百分之四十的闭区间内。"),
    ("FAL-0007", "AI判词3.pdf", "J3.md", "J3.txt",
     "预言一（事前形式，见第二章条目一）：判定服务前二集中度与争议改判率的秩相关为正且绝对值超过零点四。"),
    ("FAL-0008", "AI判词3.pdf", "J3.md", "J3.txt",
     "预言二（事前形式，见第二章条目二）：高聚集度任务类的改判率高于低聚集度任务类且差值超过五个百分点。"),
]


def norm(s):
    return re.sub(r"\s+", "", s)


def main(base):
    base = Path(base)
    for fal, pdf, md, txt, target in SRC:
        p = base / "attachments" / pdf
        pdf_sha = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "PDF_NOT_FOUND"
        mdtext = norm((base / ".." / "_mine_txt" / md).read_text(encoding="utf-8"))
        txttext = norm((base / ".." / "_mine_txt" / txt).read_text(encoding="utf-8"))
        n = norm(target)
        c1, c2 = mdtext.count(n), txttext.count(n)
        if c1 != 1 or c2 != 1:
            print(f"REFUSED {fal}: md_count={c1} txt_count={c2}")
            return 1
        out = ROOT / "sources" / f"{fal}.txt"
        out.parent.mkdir(exist_ok=True)
        out.write_text(target + "\n", encoding="utf-8", newline="\n")
        print(f"{fal}: md=1 txt=1 pdf_sha256={pdf_sha[:16]} source_sha256={hashlib.sha256(out.read_bytes()).hexdigest()[:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT.parent / "judgment-corpus")))
