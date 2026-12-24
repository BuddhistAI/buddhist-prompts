---
name: pecha-print-imposition
description: Reorder a pecha PDF (one folio side per page) into duplex A3 sheets with 3 folios each, ready to cut into piles and stack, like BDRC's Pecha Printer. Use when asked to prepare a pecha or Tibetan text PDF for printing.
---

# Pecha print imposition (cut-and-stack)

Turns a PDF with one pecha folio side per page into double-sided sheets with several folios per side (default: 3 per A3 landscape sheet). After printing, the user cuts the stack into strips and puts the piles on top of each other, and the pecha is in reading order.

## Method (from BDRC Pecha Printer, github.com/buda-base/pecha-printer)

- Pages pair into leaves: front (recto) = odd logical page, back (verso) = even.
- With F leaves and N per sheet, S = ceil(F/N) sheets. Pile k holds leaves k·S+1 … (k+1)·S and always goes in slot k (top, middle, bottom).
- Front of sheet i: fronts of leaves i, S+i, 2S+i, from top to bottom.
- Back of sheet i: backs of the same leaves in **reversed** slot order, because the sheet turns over top-to-bottom (calendar flip, the traditional upside-down pecha way).

## Defaults the user chose

- A3 **landscape**, 3 folios stacked vertically.
- **No borders**: each folio is scaled to fill its slot's height, so the rows touch. Some white remains left and right because of the folio's shape.
- **Cut marks on the last page only**: short ticks at the left and right edges where the rows meet, on the back of the last sheet. Printed sheets come out face down, so that side ends up on top of the stack and guides the cuts for the whole pile. The other sheets have no marks. Turn this off with `--no-cut-marks`.
- **Remove the coloured background**: Acrobat "Background" layers (form XObjects with PieceInfo /Private /Background) are removed. The text and frames stay.

## Steps

1. Copy the upload into the working directory. Check page sizes, rotation and cropbox with pypdf. Render a few pages small with `pdftoppm -r 30` to see what each page looks like.
2. **Check front/back pairing. This is the step people get wrong.** Each text must start on a front side. Look at the printed page or folio numbers in the margins and the headers: fronts usually show the folio number, backs the short title. Find where a text ends on a front side, or where a new text starts (title page) on what would otherwise be a back side, or where the printed numbering skips a number. Add a blank page in each of those places with `--blank-after` (1-based source page numbers). The script also pads an odd total at the end.
3. Run the script:
   ```
   python3 -I scripts/impose.py input.pdf "Name A3 3up cut-and-stack.pdf" --blank-after 9
   ```
   Options: `--paper A3|A4`, `--orientation landscape|portrait`, `--per-sheet 3`, `--blank-before`, `--fill 0.9` (leaves a gap for cutting and printer margins), `--no-cut-marks`, `--keep-background`.
4. Check the result: render sheets 1–2, one late sheet and the last page (cut marks). Make sure each back slot holds the right leaf (the back of slot 1 on sheet 1 should be source page 2) and that the background is gone.
5. Send the PDF with SendUserFile and give the printing instructions below.

## Printing instructions to give the user

- Print double-sided on the chosen paper, flipping the sheet **top-to-bottom like a wall calendar**. For landscape pages, most drivers call this "flip on short edge". Test sheet 1 first and check that the back of the top leaf is page 2, right side up.
- Keep the sheets in order, straight from the tray. The top sheet shows the cut marks: line up the guillotine on them and cut the whole stack into N strips. If the stack was turned over, the marks are on the bottom sheet instead.
- Put pile 1 (top strips) on pile 2 on pile 3. The pecha is now in reading order.
- Mention any blank backs that were added, and any empty slots on the last sheet.
