"""Build a term scheme of work (lesson list) from the teacher's Word format.

Usage:
  python3 make_scheme.py --template templates/coding_makecode_arcade_scheme_of_work.docx \
      --lessons scratch_2027.json --out "Scratch Lesson Plan for Year 1 till Year 6-2027.docx"

lessons JSON:
  {"title": "...", "intro": "...", "lessons": [["Basic", "Students will learn ..."], ...]}

The template is never changed. Fonts, bullets, borders and column widths are
copied from the template's first lesson row.
"""
import argparse
import copy
import json

import docx


def set_paragraph_text(p, text):
    """Put text in the first run (keeping its formatting) and drop the other runs."""
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def set_cell_text(cell, text):
    paras = cell.paragraphs
    set_paragraph_text(paras[0], text)
    for p in paras[1:]:
        p._p.getparent().remove(p._p)


def build(template, data, out):
    d = docx.Document(template)
    set_paragraph_text(d.paragraphs[0], data["title"])

    table = d.tables[0]
    set_cell_text(table.rows[0].cells[0], data["intro"])

    first = 2  # row 0 = intro, row 1 = header
    proto = copy.deepcopy(table.rows[first]._tr)
    for row in list(table.rows)[first:]:
        row._tr.getparent().remove(row._tr)

    for i, (lesson, objective) in enumerate(data["lessons"], start=1):
        tr = copy.deepcopy(proto)
        table._tbl.append(tr)
        cells = table.rows[-1].cells
        set_cell_text(cells[0], str(i))
        set_cell_text(cells[1], lesson)
        set_cell_text(cells[2], objective)

    cp = d.core_properties
    cp.author = cp.last_modified_by = ""
    d.save(out)
    return len(data["lessons"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True)
    ap.add_argument("--lessons", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.lessons, encoding="utf-8") as f:
        n = build(a.template, json.load(f), a.out)
    print(f"{n} lessons -> {a.out}")
