"""Assemble the Verdia Django course deck."""
import os
import sys

from pptx import Presentation
from pptx.util import Inches

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import theme  # noqa: E402
import modules_a  # noqa: E402
import modules_b  # noqa: E402
import modules_c  # noqa: E402
import modules_d  # noqa: E402


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Cover must be first: modules use len(prs.slides) for page numbers.
    theme.cover(prs)

    modules_a.module_0(prs)
    modules_a.module_1(prs)
    modules_a.module_2(prs)
    modules_a.module_3(prs)

    modules_b.module_4(prs)
    modules_b.module_5(prs)
    modules_b.module_6(prs)
    modules_b.module_7(prs)

    modules_c.module_8(prs)
    modules_c.module_9(prs)
    modules_c.module_10(prs)
    modules_c.module_11(prs)

    modules_d.module_12(prs)
    modules_d.module_13(prs)

    modules_c.appendix(prs)

    out = os.path.join(ROOT, "Verdia_Django_Course.pptx")
    prs.save(out)
    return out


if __name__ == "__main__":
    path = build()
    print("saved", path)
