#!/usr/bin/env python3
"""
Every number the manuscript prose quotes is read from the result CSVs here, so
the text cannot drift from the executed run. Nothing is hard-coded.
"""
from pathlib import Path
import pandas as pd


class Facts:
    def __init__(self, tables_dir):
        self.d = Path(tables_dir)
        self._c = {}

    def t(self, name):
        if name not in self._c:
            self._c[name] = pd.read_csv(self.d / f"{name}.csv")
        return self._c[name]

    def v(self, name, query, col, default=float("nan")):
        d = self.t(name)
        try:
            s = d.query(query)
        except Exception:
            return default
        if not len(s):
            return default
        return s.iloc[0][col]

    def f(self, name, query, col, nd=2, sign=False):
        x = self.v(name, query, col)
        if pd.isna(x):
            return "n/a"
        return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"

    def ci(self, name, query, col, lo, hi, nd=2, sign=True):
        a = self.v(name, query, col)
        b = self.v(name, query, lo)
        c = self.v(name, query, hi)
        if pd.isna(a):
            return "n/a"
        s = "+" if sign else ""
        return (f"{a:{s}.{nd}f} pp [{b:+.{nd}f}, {c:+.{nd}f}]" if sign
                else f"{a:.{nd}f} % [{b:.{nd}f}, {c:.{nd}f}]")

    def n(self, name, query=None):
        d = self.t(name)
        return len(d.query(query)) if query else len(d)

    def p(self, name, query, col):
        x = self.v(name, query, col)
        if pd.isna(x):
            return "n/a"
        if x < 1e-3:
            m, e = f"{x:.2e}".split("e")
            return f"{m} × 10−{abs(int(e))}".replace("−", "⁻")
        return f"{x:.3f}"


def pstr(x):
    """Render a p-value for running prose."""
    if x < 1e-3:
        m, e = f"{x:.1e}".split("e")
        sup = str(abs(int(e))).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
        return f"{m} × 10⁻{sup}"
    return f"{x:.3f}"
