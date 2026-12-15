---
name: sign-document
description: >-
  Insert the user's transparent handwritten signature (blue or black ink) and
  optional date, printed name, or title into any document—including PDFs, Word
  documents (.docx, .doc, .odt, .rtf), Excel spreadsheets (.xlsx), PowerPoint
  decks (.pptx), and scanned images (.png, .jpg)—with visual grid inspection
  and verification. Use whenever the user asks to sign a document, add their
  signature, digitally sign a PDF/Word/form, stamp a signature and date, or
  extract a new transparent signature from a photo.
---

# Sign Document

Insert the user's transparent handwritten signature cleanly into any document, with visual placement inspection and post-signing verification.

## Supply a Signature Image

Use a transparent PNG supplied by the signer and pass its path with `--sig-path` on each signing command. Keep the image outside the checkout. Get the signer’s authorization before applying the image.

All signing operations are handled by the self-contained `uv` script [scripts/sign_doc.py](./scripts/sign_doc.py).

## Core Workflow (Always Follow)

1. **Never overwrite the original** unless the user explicitly asks for `--in-place`. By default, the script writes `<stem>_signed.<ext>` alongside the input file.
2. **Inspect first** — Never guess coordinates. Inspect the document structure and, for PDFs or images, render the target page with `--grid` and view it using `read_file`.
3. **Sign** — Run the appropriate subcommand with `--render-preview <tmp_png>` (for PDF/DOCX).
4. **Visually verify** — Open the rendered preview PNG with `read_file` to confirm alignment, scale, transparency, and zero overlap with surrounding text. If placement or scale looks off, adjust `--x`/`--y`/`--dx`/`--dy`/`--width` and re-verify before reporting completion.

---

## Format-Specific Procedures

Let `SCRIPT=./sign-document/scripts/sign_doc.py`.

### 1. PDF (`.pdf`)

**Step 1 — Inspect anchors and render gridded page:**
```bash
uv run "$SCRIPT" inspect /path/to/doc.pdf \
  --pages last --grid --render-dir /tmp/sign_inspect
```
View `/tmp/sign_inspect/<stem>_pageN.png` with `read_file`. The red grid displays both normalized fractions (`0.0`–`1.0`) and PDF points (`pt`).

**Step 2 — Sign by anchor text OR exact coordinates:**

- *Anchor-based (best for text PDFs with a "Signature" line):*
  ```bash
  uv run "$SCRIPT" sign-pdf /path/to/doc.pdf --sig-path "/path/to/signature.png" \
    --page last --anchor "Signature" --position above --width 150 \
    --date --date-anchor "Date" \
    --render-preview /tmp/sign_inspect/preview.png
  ```
- *Coordinate-based (best for scanned PDFs or exact visual placement on a line):*
  Use `--norm` (0..1 fractions) and `--anchor-bottom` so `--y` aligns the bottom of the signature directly onto the signature line:
  ```bash
  uv run "$SCRIPT" sign-pdf /path/to/doc.pdf --sig-path "/path/to/signature.png" \
    --page last --norm --x 0.14 --y 0.82 --width 0.24 --anchor-bottom \
    --date --date-x 0.65 --date-y 0.815 \
    --render-preview /tmp/sign_inspect/preview.png
  ```

Useful PDF options:
- `--ink black` for black ink (default: `blue`).
- `--dx <pt> --dy <pt>` to fine-tune position in points.
- `--name "<Signer name>" --title "..."` to print name/title below the signature.
- `--date-text "November 24, 2026"` or `--date-format "%B %d, %Y"` to control date formatting.
- `--flatten` if the user wants a non-editable flattened PDF.

### 2. Word (`.docx`)

**Step 1 — Inspect paragraphs, tables, and anchors:**
```bash
uv run "$SCRIPT" inspect /path/to/doc.docx
```

**Step 2 — Insert signature:**
- *By placeholder:* `--placeholder "{{SIGNATURE}}"`
- *By anchor text:* `--anchor "Sincerely," --position after` (or `--position before` / `inline`)
- *By paragraph index:* `--paragraph 18 --position after`
- *Into a table cell:* `--table 0 --row 2 --col 1`

```bash
uv run "$SCRIPT" sign-docx /path/to/doc.docx --sig-path "/path/to/signature.png" \
  --anchor "Signature:" --position after --width-inches 1.8 \
  --date --render-preview /tmp/sign_inspect/preview.png
```
Add `--export-pdf /path/to/doc_signed.pdf` if the user also wants a signed PDF copy.

### 3. Legacy Office / OpenDocument (`.doc`, `.odt`, `.rtf`)

Convert to `.docx` (to keep editable) or `.pdf` (for final signed delivery) via LibreOffice, then sign using the PDF or DOCX workflow:
```bash
libreoffice --headless --convert-to docx --outdir /tmp /path/to/doc.odt
# or --convert-to pdf
```

### 4. Excel (`.xlsx`)

```bash
uv run "$SCRIPT" inspect /path/to/sheet.xlsx
uv run "$SCRIPT" sign-xlsx /path/to/sheet.xlsx --sig-path "/path/to/signature.png" --cell B24 --width-px 220
```

### 5. PowerPoint (`.pptx`)

```bash
uv run "$SCRIPT" inspect /path/to/deck.pptx
uv run "$SCRIPT" sign-pptx /path/to/deck.pptx --sig-path "/path/to/signature.png" --slide last --norm --x 0.65 --y 0.78 --width 0.22
```

### 6. Scanned Forms / Images (`.png`, `.jpg`, `.webp`, `.tiff`)

```bash
uv run "$SCRIPT" inspect /path/to/form.jpg --grid --render-dir /tmp/sign_inspect
uv run "$SCRIPT" sign-image /path/to/form.jpg --sig-path "/path/to/signature.png" --norm --x 0.15 --y 0.85 --width 0.25 --anchor-bottom
```
Inspect the output image directly with `read_file`.

---

## Updating or Adding a Signature

To extract a signature or initials image from a photo on white or light paper, run the command from a private working directory:
```bash
uv run "$SCRIPT" extract-signature /path/to/photo.jpg --prefix signature
# or --prefix initials
```
Always inspect the extracted PNG with `read_file` to verify clean background removal.

## Cryptographic Digital Signatures (Certificate-Backed PDFs)

The default workflow inserts a **visual handwritten signature**. If the user explicitly asks for a **cryptographic digital signature** (verifiable in Adobe Acrobat with a certificate/timestamp):
1. Ask the user for their PKCS#12 certificate file (`.p12` / `.pfx`) and passphrase (never fabricate a self-signed certificate unless they explicitly request one for testing).
2. Sign the PDF cryptographically using `uv run --with pyhanko python3 ...` (combining visual stamp + PKCS#12 signature field).
