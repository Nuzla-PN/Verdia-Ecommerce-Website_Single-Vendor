"""Layout QA for the generated deck: bounds, text overflow, table growth."""
import math
from pptx import Presentation
from pptx.util import Emu

EMU = 914400.0
SW, SH = 13.333, 7.5


def inches(v):
    return v / EMU


def est_lines(value, width_in, size_pt, char_factor=0.50):
    cpl = max(6, int(width_in * 72 / (char_factor * size_pt)))
    lines = 0
    for para in str(value).split("\n"):
        lines += max(1, math.ceil(len(para) / cpl))
    return lines


p = Presentation(r"Verdia_Django_Course.pptx")
issues = []

for idx, slide in enumerate(p.slides, 1):
    for sh in slide.shapes:
        try:
            x, y = inches(sh.left), inches(sh.top)
            w, h = inches(sh.width), inches(sh.height)
        except Exception:
            continue

        if x < -0.03 or y < -0.03 or x + w > SW + 0.03 or y + h > SH + 0.03:
            issues.append((idx, "OUT_OF_BOUNDS", sh.shape_type,
                           round(x, 2), round(y, 2), round(w, 2), round(h, 2)))

        if sh.has_text_frame and sh.text_frame.text.strip():
            tf = sh.text_frame
            avail_w = w - inches(tf.margin_left) - inches(tf.margin_right)
            avail_h = h - inches(tf.margin_top) - inches(tf.margin_bottom)
            need = 0.0
            for para in tf.paragraphs:
                txt = "".join(r.text for r in para.runs)
                if not txt:
                    continue
                size = max((r.font.size.pt for r in para.runs
                            if r.font.size is not None), default=18)
                wrap = tf.word_wrap is not False
                if wrap:
                    n = est_lines(txt, max(avail_w, 0.1), size)
                else:
                    n = 1
                ls = para.line_spacing or 1.0
                need += n * size * 1.22 * ls / 72
                need += (para.space_after.pt / 72) if para.space_after else 0
            if need > avail_h * 1.18 + 0.03:
                issues.append((idx, "TEXT_OVERFLOW", round(need, 2),
                               round(avail_h, 2), sh.text_frame.text[:55].replace("\n", " | ")))

        if sh.has_table:
            tbl = sh.table
            total_need = 0.0
            for r_i, row in enumerate(tbl.rows):
                row_need = 0.0
                for c_i, cell in enumerate(row.cells):
                    cw = inches(tbl.columns[c_i].width)
                    txt = cell.text
                    size = 11.0
                    for para in cell.text_frame.paragraphs:
                        for run in para.runs:
                            if run.font.size:
                                size = max(size, run.font.size.pt)
                    n = est_lines(txt, max(cw - 0.2, 0.2), size)
                    row_need = max(row_need, n * size * 1.28 / 72 + 0.12)
                total_need += row_need
            avail = inches(sh.height)
            bottom = inches(sh.top) + total_need
            if total_need > avail * 1.15 or bottom > 6.95:
                issues.append((idx, "TABLE_GROWTH", round(total_need, 2),
                               round(avail, 2), round(bottom, 2)))

print("total issues:", len(issues))
from collections import Counter
print(Counter(i[1] for i in issues))
for item in issues:
    print(item)
