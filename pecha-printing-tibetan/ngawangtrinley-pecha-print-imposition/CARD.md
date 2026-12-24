---
title: Pecha print imposition (cut and stack)
kind: skill
file: SKILL.md
summary: Reorders a pecha PDF into double-sided A3 sheets with 3 folios each, so you can print, cut the stack into strips and put the piles together in reading order.
topic: pecha-printing
language: tibetan
authors: Ngawang Trinley (WeBuddhist)
github: ngawangtrinley
license: MIT
version: 0.1.0
shared: 2026-12-24
---

# Pecha print imposition (cut and stack)

**What it is and what it does:** a skill with a Python script. It takes a PDF with one pecha folio side per page and makes a PDF ready to print double-sided: 3 folios per A3 landscape sheet by default. After printing, you cut the whole stack into 3 strips and put pile 1 on pile 2 on pile 3. The pecha is then in reading order. It uses the same method as the BDRC [Pecha Printer](https://github.com/buda-base/pecha-printer).

**Who it is for:** people who print pechas for practice, study or ceremonies: temples, Dharma centres, editors.

## What it does

- Pairs pages into leaves (front and back) and splits the leaves into 3 piles. Pile 1 goes in the top slot of every sheet, pile 2 in the middle, pile 3 at the bottom.
- Puts the backs in reversed slot order, so the sheet turns over top to bottom, the traditional upside-down pecha way.
- Scales each folio to fill its row, with no borders.
- Removes Acrobat "Background" layers, for example a coloured band behind the text.
- Draws cut marks on the last page only. That page is on top of the printed stack when the printer stacks sheets face down.
- The instructions tell the agent to check the folio numbers, so every text starts on a front side, and to add blank pages where needed.

## How to use it

In Claude Code, copy this folder into `~/.claude/skills/pecha-print-imposition/`. Then give the agent a pecha PDF and ask it to prepare it for printing. You can also run the script by itself (needs `pip install pypdf`):

```
python3 scripts/impose.py input.pdf output.pdf --blank-after 9
```

Options: `--paper A3|A4`, `--orientation landscape|portrait`, `--per-sheet 3`, `--blank-after`, `--blank-before`, `--fill 0.9`, `--no-cut-marks`, `--keep-background`.

Made and tested with Claude Opus 5.5 in Claude.

## Example

Input: a 74-page Tibetan practice text (two texts in one PDF, the first one ending on a front side). Run with `--blank-after 9`. Output: 38 leaves on 13 A3 sheets (26 PDF pages), piles of leaves 1–13, 14–26 and 27–38.

## Limits

- Tested on one PDF only. Check the first sheet before printing everything.
- Which printer setting gives the top-to-bottom flip ("flip on short edge" for landscape in most drivers) depends on the printer.
- The agent must find where blank pages are needed by reading the folio numbers. The script does not detect this.
- Removing the background only works when it is an Acrobat "Background" layer.

## Credits and sources

The page order follows BDRC's [Pecha Printer](https://github.com/buda-base/pecha-printer) (Buddhist Digital Resource Center, Apache License 2.0). The script here is new code and does not copy Pecha Printer's code.
