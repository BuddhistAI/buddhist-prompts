#!/usr/bin/env python3
"""Impose pecha folios N-up (default 3) for duplex cut-and-stack printing.

Method (same as BDRC Pecha Printer): pages are paired into leaves
(front, back). Leaves are split into N consecutive piles; pile k goes in
slot k (top..bottom) of every sheet. Backs use reversed slot order, so the
sheet is flipped top-to-bottom (calendar flip). After cutting, stack
pile 1 on pile 2 on pile 3 ... and the pecha is in reading order.
"""
import argparse, math
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
from pypdf.generic import ContentStream, DecodedStreamObject, NameObject

SIZES = {"A3": (841.89, 1190.55), "A4": (595.28, 841.89)}

def is_background(xobj):
    try:
        o = xobj.get_object()
        pi = o.get("/PieceInfo", {})
        return pi.get("/ADBE_CompoundType", {}).get("/Private") == "/Background"
    except Exception:
        return False

def strip_background(page, reader):
    xo = page.get("/Resources", {}).get("/XObject", {})
    names = {k for k, v in xo.items() if is_background(v)}
    if not names:
        return 0
    cs = ContentStream(page.get_contents(), reader)
    before = len(cs.operations)
    cs.operations = [op for op in cs.operations
                     if not (op[1] == b"Do" and op[0] and op[0][0] in names)]
    page.replace_contents(cs)
    return before - len(cs.operations)

def add_cut_marks(page, W, H, N, slotH, tick=40.0):
    """Ticks at the left and right edges at each row boundary.
    Drawn on the last PDF page: from a face-down output tray, that side
    is on top of the printed stack, so it guides the cuts for the whole pile."""
    ops = ["q", "0 G", "0.6 w"]
    for k in range(1, N):
        y = H - k * slotH
        ops += [f"0 {y:.2f} m {tick:.2f} {y:.2f} l S",
                f"{W - tick:.2f} {y:.2f} m {W:.2f} {y:.2f} l S"]
    ops.append("Q")
    marks = PageObject.create_blank_page(width=W, height=H)
    st = DecodedStreamObject(); st.set_data(("\n".join(ops)).encode())
    marks[NameObject("/Contents")] = st
    page.merge_page(marks)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--paper", default="A3", choices=SIZES)
    ap.add_argument("--orientation", default="landscape", choices=["landscape", "portrait"])
    ap.add_argument("--per-sheet", type=int, default=3)
    ap.add_argument("--blank-after", default="",
                    help="comma list of 1-based source page numbers to follow with a blank page "
                         "(e.g. where a text ends on a front side)")
    ap.add_argument("--blank-before", default="",
                    help="comma list of 1-based source pages to precede with a blank page")
    ap.add_argument("--fill", type=float, default=1.0,
                    help="fraction of the slot to fill; 1.0 = no borders")
    ap.add_argument("--no-cut-marks", action="store_true",
                    help="don't draw cut marks on the last page (back of the last sheet)")
    ap.add_argument("--keep-background", action="store_true",
                    help="keep Acrobat 'Background' layers (removed by default)")
    a = ap.parse_args()

    r = PdfReader(a.input)
    after = {int(x) for x in a.blank_after.split(",") if x.strip()}
    before = {int(x) for x in a.blank_before.split(",") if x.strip()}
    L, removed = [], 0
    for n, p in enumerate(r.pages, 1):
        if not a.keep_background:
            removed += strip_background(p, r)
        p.transfer_rotation_to_content()
        if n in before: L.append(None)
        L.append(p)
        if n in after: L.append(None)
    if len(L) % 2: L.append(None)

    W, H = SIZES[a.paper]
    if a.orientation == "landscape": W, H = H, W
    N = a.per_sheet
    slotH = H / N
    F = len(L) // 2
    S = math.ceil(F / N)

    def place(sheet, pg, slot):
        if pg is None: return
        cb = pg.cropbox
        x0, y0, w, h = float(cb.left), float(cb.bottom), float(cb.width), float(cb.height)
        s = min(W / w, slotH / h) * a.fill
        tx = (W - w * s) / 2 - x0 * s
        ty = H - slot * slotH - slotH / 2 - h * s / 2 - y0 * s
        sheet.merge_transformed_page(pg, Transformation().scale(s).translate(tx, ty))

    leaf = lambda f: (L[2*f], L[2*f+1]) if f < F else (None, None)
    w = PdfWriter()
    for i in range(S):
        fr = PageObject.create_blank_page(width=W, height=H)
        bk = PageObject.create_blank_page(width=W, height=H)
        fs = [k * S + i for k in range(N)]
        for slot, f in enumerate(fs): place(fr, leaf(f)[0], slot)
        for slot, f in enumerate(reversed(fs)): place(bk, leaf(f)[1], slot)
        w.add_page(fr); w.add_page(bk)
    if not a.no_cut_marks:
        add_cut_marks(w.pages[-1], W, H, N, slotH)
    w.write(a.output)
    print(f"{len(r.pages)} source pages -> {F} leaves -> {S} sheets ({2*S} PDF pages), "
          f"{a.paper} {a.orientation}, {N} per sheet; background ops removed: {removed}; "
          f"cut marks: {'no' if a.no_cut_marks else 'last page'}")
    for k in range(N):
        lo, hi = k*S + 1, min((k+1)*S, F)
        print(f"  pile {k+1} (slot {k+1}): leaves {lo}-{hi}")

if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore", category=DeprecationWarning)
    main()
