"""书例按题面生成记录。只接收转录四柱、年份、可指认的书载大运。"""
from pathlib import Path
import sys

from yuanhai.engine import appointment, calendar
from yuanhai.tools.r55_freeze import DOCS, read, write


def scan(panel):
    out = {}
    for ident, text, windows in panel:
        p = text.split()
        rows = []
        for y, luck in windows:
            year = calendar.year_ganzhi_of_astro_year(y)
            row = {"纪年": y, "流年": year, "不加运": appointment.marks(p, year)}
            if luck:
                row["运"] = luck
                row["加运"] = appointment.marks(p, year, luck)
            rows.append(row)
        out[ident] = rows
    return out


if __name__ == "__main__":
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS / "r62_frozen.json", scan(read("r62_panel.json")))
