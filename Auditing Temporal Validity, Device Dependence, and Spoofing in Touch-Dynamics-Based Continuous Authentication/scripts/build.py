#!/usr/bin/env python3
"""Assemble the revised manuscript.

    python build.py <tables-dir> <figures-dir> <out.docx>
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from msbuild import Manuscript
from facts import Facts
import part_a, part_b, part_c, part_d, part_e, part_f

TABLES = Path(sys.argv[1])
FIGS = Path(sys.argv[2])
OUT = Path(sys.argv[3])

m = Manuscript(TABLES)
F = Facts(TABLES)

for part in (part_a, part_b, part_c, part_d, part_e, part_f):
    part.build(m, F, FIGS)

m.save(OUT)
print(f"wrote {OUT}")
print(f"  figures: {m.fig_n}   tables: {m.tab_n}   algorithms: {m.alg_n}")
