#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pillow>=10.0.0",
#   "numpy>=1.26.0",
#   "pymupdf>=1.24.0",
#   "python-docx>=1.1.0",
#   "openpyxl>=3.1.0",
#   "python-pptx>=1.0.0",
# ]
# ///
"""
sign_doc.py — Inspect and insert transparent handwritten signatures into
PDF, Word (.docx), Excel (.xlsx), PowerPoint (.pptx), and image files.
"""

from __future__ import annotations

import argparse
import datetime
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf as fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SKILL_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = SKILL_DIR / "resources"

DEFAULT_ANCHORS = [
    "signature",
    "signed",
    "firma",
    "sign here",
    "applicant",
    "authorized",
    "sincerely",
    "atentamente",
    "date",
    "fecha",
    "____",
    "{{signature}}",
    "[signature]",
]


def resolve_sig_path(ink: str, sig_path: str | None) -> Path:
    if sig_path:
        p = Path(sig_path).expanduser().resolve()
        if not p.exists():
            sys.exit(f"Error: signature image not found: {p}")
        return p
    filename = "signature-black.png" if ink == "black" else "signature-blue.png"
    p = RESOURCES_DIR / filename
    if not p.exists():
        sys.exit(
            f"Error: default signature asset not found at {p}. "
            "Provide --sig-path or run extract-signature first."
        )
    return p


def default_output_path(input_path: Path, suffix: str = "_signed") -> Path:
    return input_path.with_name(f"{input_path.stem}{suffix}{input_path.suffix}")


def load_signature_rgba(sig_path: Path, opacity: float = 1.0, rotation: float = 0.0) -> Image.Image:
    img = Image.open(sig_path).convert("RGBA")
    if rotation != 0.0:
        img = img.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
    if opacity < 1.0:
        r, g, b, a = img.split()
        a = a.point(lambda v: int(v * max(0.0, min(1.0, opacity))))
        img = Image.merge("RGBA", (r, g, b, a))
    return img


def draw_grid_on_image(img: Image.Image, page_w_pt: float | None = None, page_h_pt: float | None = None) -> Image.Image:
    """Overlay a subtle 10% normalized coordinate grid (and optional pt labels) for visual placement."""
    out = img.convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = out.size
    font = ImageFont.load_default()

    for i in range(1, 10):
        frac = i / 10.0
        x = int(w * frac)
        y = int(h * frac)
        color = (220, 40, 40, 95) if i % 2 == 0 else (220, 40, 40, 50)
        draw.line([(x, 0), (x, h)], fill=color, width=1)
        draw.line([(0, y), (w, y)], fill=color, width=1)

        xlabel = f"x={frac:.1f}"
        ylabel = f"y={frac:.1f}"
        if page_w_pt and page_h_pt:
            xlabel += f" ({int(page_w_pt * frac)}pt)"
            ylabel += f" ({int(page_h_pt * frac)}pt)"
        draw.rectangle([x + 2, 2, x + 92, 16], fill=(255, 255, 255, 200))
        draw.text((x + 4, 4), xlabel, fill=(180, 0, 0, 230), font=font)
        draw.rectangle([2, y + 2, 92, y + 16], fill=(255, 255, 255, 200))
        draw.text((4, y + 4), ylabel, fill=(180, 0, 0, 230), font=font)

    return Image.alpha_composite(out, overlay).convert("RGB")


def parse_page_spec(spec: str, total_pages: int) -> list[int]:
    """Parse 'last', 'all', '1', '1,3,last' into sorted 0-based page indices."""
    indices: set[int] = set()
    for part in spec.split(","):
        part = part.strip().lower()
        if not part:
            continue
        if part == "all":
            indices.update(range(total_pages))
        elif part == "last":
            indices.add(total_pages - 1)
        elif "-" in part:
            a, b = part.split("-", 1)
            start = total_pages if a == "last" else int(a)
            end = total_pages if b == "last" else int(b)
            for p in range(max(1, start), min(total_pages, end) + 1):
                indices.add(p - 1)
        else:
            p = int(part)
            if 1 <= p <= total_pages:
                indices.add(p - 1)
    return sorted(indices)


def render_pdf_page(pdf_path: Path, page_index: int, out_png: Path, dpi: int = 150, grid: bool = False) -> None:
    doc = fitz.open(str(pdf_path))
    page = doc[page_index]
    pix = page.get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    if grid:
        img = draw_grid_on_image(img, page.rect.width, page.rect.height)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_png))
    doc.close()


def convert_office_to_pdf(input_path: Path, out_dir: Path) -> Path:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        sys.exit("Error: libreoffice/soffice is required for Office-to-PDF conversion.")
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lo_profile_") as lo_profile:
        cmd = [
            soffice,
            "--headless",
            f"-env:UserInstallation=file://{lo_profile}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out_dir),
            str(input_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"LibreOffice conversion failed:\n{res.stderr}\n{res.stdout}")
    pdf_path = out_dir / f"{input_path.stem}.pdf"
    if not pdf_path.exists():
        sys.exit(f"Expected converted PDF not found: {pdf_path}")
    return pdf_path


# ---------------------------------------------------------------------------
# INSPECT
# ---------------------------------------------------------------------------
def cmd_inspect(args: argparse.Namespace) -> None:
    path = Path(args.file).expanduser().resolve()
    if not path.exists():
        sys.exit(f"Error: file not found: {path}")

    ext = path.suffix.lower()
    search_terms = [t.lower() for t in (args.search or [])] or DEFAULT_ANCHORS

    if ext == ".pdf":
        doc = fitz.open(str(path))
        print(f"PDF: {path}")
        print(f"Pages: {len(doc)}")
        for i, page in enumerate(doc):
            r = page.rect
            print(f"  Page {i + 1}: {r.width:.1f} x {r.height:.1f} pt ({r.width / 72:.2f} x {r.height / 72:.2f} in)")
            for term in search_terms:
                rects = page.search_for(term)
                for rect in rects:
                    print(
                        f"    [match '{term}'] pt=({rect.x0:.1f}, {rect.y0:.1f}, {rect.x1:.1f}, {rect.y1:.1f}) "
                        f"norm=({rect.x0 / r.width:.3f}, {rect.y0 / r.height:.3f}, {rect.x1 / r.width:.3f}, {rect.y1 / r.height:.3f})"
                    )
        if args.render_dir:
            out_dir = Path(args.render_dir).expanduser().resolve()
            out_dir.mkdir(parents=True, exist_ok=True)
            pages = parse_page_spec(args.pages, len(doc))
            for idx in pages:
                out_png = out_dir / f"{path.stem}_page{idx + 1}.png"
                render_pdf_page(path, idx, out_png, dpi=args.dpi, grid=args.grid)
                print(f"Rendered: {out_png}")
        doc.close()

    elif ext == ".docx":
        from docx import Document

        doc = Document(str(path))
        print(f"DOCX: {path}")
        print(f"Paragraphs: {len(doc.paragraphs)} | Tables: {len(doc.tables)}")
        for i, p in enumerate(doc.paragraphs):
            txt = p.text.strip()
            if not txt:
                continue
            marker = "  <-- ANCHOR?" if any(t in txt.lower() for t in search_terms) else ""
            preview = txt if len(txt) <= 100 else txt[:97] + "..."
            print(f"  P[{i}]: {preview}{marker}")
        for ti, table in enumerate(doc.tables):
            print(f"  Table[{ti}]: {len(table.rows)} rows x {len(table.columns)} cols")
            for ri, row in enumerate(table.rows):
                for ci, cell in enumerate(row.cells):
                    txt = cell.text.strip().replace("\n", " | ")
                    if txt:
                        marker = "  <-- ANCHOR?" if any(t in txt.lower() for t in search_terms) else ""
                        preview = txt if len(txt) <= 80 else txt[:77] + "..."
                        print(f"    T[{ti}][{ri},{ci}]: {preview}{marker}")
        if args.render_dir:
            with tempfile.TemporaryDirectory() as tmp:
                tmp_pdf = convert_office_to_pdf(path, Path(tmp))
                pdf_doc = fitz.open(str(tmp_pdf))
                out_dir = Path(args.render_dir).expanduser().resolve()
                out_dir.mkdir(parents=True, exist_ok=True)
                for idx in parse_page_spec(args.pages, len(pdf_doc)):
                    out_png = out_dir / f"{path.stem}_page{idx + 1}.png"
                    render_pdf_page(tmp_pdf, idx, out_png, dpi=args.dpi, grid=args.grid)
                    print(f"Rendered: {out_png}")
                pdf_doc.close()

    elif ext == ".xlsx":
        import openpyxl

        wb = openpyxl.load_workbook(str(path), data_only=True)
        print(f"XLSX: {path}")
        print(f"Sheets: {wb.sheetnames}")
        for name in wb.sheetnames:
            ws = wb[name]
            print(f"  Sheet '{name}': {ws.max_row} rows x {ws.max_column} cols")
            for row in ws.iter_rows(values_only=False):
                for cell in row:
                    if cell.value is not None:
                        s = str(cell.value).strip()
                        if any(t in s.lower() for t in search_terms):
                            print(f"    [{name}!{cell.coordinate}]: {s}")

    elif ext == ".pptx":
        from pptx import Presentation

        prs = Presentation(str(path))
        w_in = prs.slide_width.inches
        h_in = prs.slide_height.inches
        print(f"PPTX: {path}")
        print(f"Slides: {len(prs.slides)} ({w_in:.2f} x {h_in:.2f} in)")
        for si, slide in enumerate(prs.slides):
            print(f"  Slide {si + 1}:")
            for sh in slide.shapes:
                if sh.has_text_frame and sh.text_frame.text.strip():
                    txt = sh.text_frame.text.strip().replace("\n", " | ")
                    marker = "  <-- ANCHOR?" if any(t in txt.lower() for t in search_terms) else ""
                    print(f"    ({sh.left.inches:.2f}, {sh.top.inches:.2f} in): {txt[:80]}{marker}")

    elif ext in {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp"}:
        img = Image.open(path)
        print(f"Image: {path} | Size: {img.width} x {img.height} px | Mode: {img.mode}")
        if args.render_dir:
            out_dir = Path(args.render_dir).expanduser().resolve()
            out_dir.mkdir(parents=True, exist_ok=True)
            out_png = out_dir / f"{path.stem}_grid.png"
            out_img = draw_grid_on_image(img) if args.grid else img.convert("RGB")
            out_img.save(str(out_png))
            print(f"Rendered: {out_png}")

    else:
        print(f"Unsupported direct inspection for '{ext}'. Convert via LibreOffice to PDF or DOCX first.")


# ---------------------------------------------------------------------------
# SIGN PDF
# ---------------------------------------------------------------------------
def cmd_sign_pdf(args: argparse.Namespace) -> None:
    in_path = Path(args.input).expanduser().resolve()
    if not in_path.exists():
        sys.exit(f"Error: input PDF not found: {in_path}")

    out_path = in_path if args.in_place else (Path(args.output).expanduser().resolve() if args.output else default_output_path(in_path))
    sig_path = resolve_sig_path(args.ink, args.sig_path)
    sig_img = load_signature_rgba(sig_path, opacity=args.opacity, rotation=args.rotation)
    sig_aspect = sig_img.height / sig_img.width

    buf = io.BytesIO()
    sig_img.save(buf, format="PNG")
    sig_bytes = buf.getvalue()

    doc = fitz.open(str(in_path))
    pages = parse_page_spec(args.page, len(doc))
    if not pages:
        sys.exit(f"Error: invalid page spec '{args.page}' for {len(doc)}-page PDF.")

    date_str = None
    if args.date_text:
        date_str = args.date_text
    elif args.date:
        date_str = datetime.date.today().strftime(args.date_format)

    ink_color = (0.08, 0.08, 0.08) if args.ink == "black" else (0.07, 0.06, 0.37)

    for page_idx in pages:
        page = doc[page_idx]
        pw, ph = page.rect.width, page.rect.height

        # Determine signature width in points
        if args.norm:
            sig_w = (args.width if args.width is not None else 0.25) * pw
        else:
            sig_w = args.width if args.width is not None else 140.0
        sig_h = sig_w * sig_aspect

        # Determine (x0, y0) top-left of signature rect
        if args.anchor:
            matches = page.search_for(args.anchor)
            if not matches:
                sys.exit(f"Error: anchor text '{args.anchor}' not found on page {page_idx + 1}.")
            match_idx = args.anchor_index if args.anchor_index < len(matches) else -1
            m = matches[match_idx]
            if args.position == "above":
                x0 = m.x0 + args.dx
                y0 = m.y0 - sig_h - 2.0 + args.dy
            elif args.position == "below":
                x0 = m.x0 + args.dx
                y0 = m.y1 + 4.0 + args.dy
            elif args.position == "right":
                x0 = m.x1 + 8.0 + args.dx
                y0 = m.y1 - sig_h * 0.78 + args.dy
            else:  # "on"
                x0 = m.x0 + args.dx
                y0 = m.y0 + args.dy
        else:
            if args.x is None or args.y is None:
                # Sensible fallback: bottom-left signature area
                x0 = pw * 0.12
                y0 = ph * 0.80
            elif args.norm:
                x0 = args.x * pw
                y0 = (args.y * ph - sig_h) if args.anchor_bottom else (args.y * ph)
            else:
                x0 = args.x
                y0 = (args.y - sig_h) if args.anchor_bottom else args.y
            x0 += args.dx
            y0 += args.dy

        sig_rect = fitz.Rect(x0, y0, x0 + sig_w, y0 + sig_h)
        page.insert_image(sig_rect, stream=sig_bytes, keep_proportion=True, overlay=True)
        print(
            f"Inserted signature on page {page_idx + 1} at "
            f"pt=({sig_rect.x0:.1f}, {sig_rect.y0:.1f}, {sig_rect.x1:.1f}, {sig_rect.y1:.1f})"
        )

        # Optional printed name / title below signature
        text_y = sig_rect.y1 + 12.0
        if args.name:
            page.insert_text((sig_rect.x0, text_y), args.name, fontsize=args.font_size, fontname="helv", color=ink_color)
            text_y += args.font_size + 3.0
        if args.title:
            page.insert_text((sig_rect.x0, text_y), args.title, fontsize=max(8.0, args.font_size - 1), fontname="helv", color=ink_color)
            text_y += args.font_size + 3.0

        # Optional date stamp
        if date_str:
            if args.date_anchor:
                dmatches = page.search_for(args.date_anchor)
                if dmatches:
                    dm = dmatches[-1]
                    dx, dy = dm.x1 + 8.0, dm.y1 - 1.0
                else:
                    dx, dy = sig_rect.x0, text_y
            elif args.date_x is not None and args.date_y is not None:
                dx = args.date_x * pw if args.norm else args.date_x
                dy = args.date_y * ph if args.norm else args.date_y
            else:
                dx, dy = sig_rect.x0, text_y
            page.insert_text((dx, dy), date_str, fontsize=args.font_size, fontname="helv", color=ink_color)
            print(f"Inserted date '{date_str}' on page {page_idx + 1} at pt=({dx:.1f}, {dy:.1f})")

    if args.flatten:
        flat_doc = fitz.open()
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            new_page = flat_doc.new_page(width=page.rect.width, height=page.rect.height)
            new_page.insert_image(new_page.rect, stream=pix.tobytes("png"))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        flat_doc.save(str(out_path), deflate=True)
        flat_doc.close()
        doc.close()
    else:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path == in_path:
            tmp_out = out_path.with_suffix(".tmp.pdf")
            doc.save(str(tmp_out), deflate=True)
            doc.close()
            tmp_out.replace(out_path)
        else:
            doc.save(str(out_path), deflate=True)
            doc.close()

    print(f"Saved signed PDF: {out_path}")

    if args.render_preview:
        preview_path = Path(args.render_preview).expanduser().resolve()
        render_pdf_page(out_path, pages[0], preview_path, dpi=150, grid=False)
        print(f"Rendered preview: {preview_path}")


# ---------------------------------------------------------------------------
# SIGN DOCX
# ---------------------------------------------------------------------------
def _insert_paragraph_before_or_after(paragraph, position: str):
    from docx.oxml import OxmlElement
    from docx.text.paragraph import Paragraph

    if position == "before":
        return paragraph.insert_paragraph_before()
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    return Paragraph(new_p, paragraph._parent)


def _set_alignment(paragraph, align: str) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    mapping = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }
    paragraph.alignment = mapping.get(align, WD_ALIGN_PARAGRAPH.LEFT)


def cmd_sign_docx(args: argparse.Namespace) -> None:
    from docx import Document
    from docx.shared import Inches

    in_path = Path(args.input).expanduser().resolve()
    if not in_path.exists():
        sys.exit(f"Error: input DOCX not found: {in_path}")

    out_path = in_path if args.in_place else (Path(args.output).expanduser().resolve() if args.output else default_output_path(in_path))
    sig_path = resolve_sig_path(args.ink, args.sig_path)

    # Save possibly rotated/opacity-adjusted PNG to a temp file for python-docx
    sig_img = load_signature_rgba(sig_path, opacity=args.opacity, rotation=args.rotation)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
        tmp_sig = Path(tf.name)
        sig_img.save(str(tmp_sig))

    try:
        doc = Document(str(in_path))
        width = Inches(args.width_inches)
        inserted_para = None

        if args.placeholder:
            replaced = False
            for p in doc.paragraphs:
                if args.placeholder in p.text:
                    p.text = p.text.replace(args.placeholder, "").strip()
                    run = p.add_run()
                    run.add_picture(str(tmp_sig), width=width)
                    _set_alignment(p, args.align)
                    inserted_para = p
                    replaced = True
                    break
            if not replaced:
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            for p in cell.paragraphs:
                                if args.placeholder in p.text:
                                    p.text = p.text.replace(args.placeholder, "").strip()
                                    run = p.add_run()
                                    run.add_picture(str(tmp_sig), width=width)
                                    _set_alignment(p, args.align)
                                    inserted_para = p
                                    replaced = True
                                    break
                            if replaced:
                                break
                        if replaced:
                            break
                    if replaced:
                        break
            if not replaced:
                sys.exit(f"Error: placeholder '{args.placeholder}' not found in DOCX.")

        elif args.table is not None:
            cell = doc.tables[args.table].rows[args.row].cells[args.col]
            p = cell.paragraphs[0] if (len(cell.paragraphs) == 1 and not cell.paragraphs[0].text.strip()) else cell.add_paragraph()
            _set_alignment(p, args.align)
            p.add_run().add_picture(str(tmp_sig), width=width)
            inserted_para = p

        elif args.paragraph is not None:
            target = doc.paragraphs[args.paragraph]
            if args.position == "inline":
                target.add_run(" ").add_picture(str(tmp_sig), width=width)
                inserted_para = target
            else:
                p = _insert_paragraph_before_or_after(target, args.position)
                _set_alignment(p, args.align)
                p.add_run().add_picture(str(tmp_sig), width=width)
                inserted_para = p

        elif args.anchor:
            needle = args.anchor.lower()
            target = None
            for p in doc.paragraphs:
                if needle in p.text.lower():
                    target = p
            if target is not None:
                if args.position == "inline":
                    target.add_run(" ").add_picture(str(tmp_sig), width=width)
                    inserted_para = target
                else:
                    p = _insert_paragraph_before_or_after(target, args.position)
                    _set_alignment(p, args.align)
                    p.add_run().add_picture(str(tmp_sig), width=width)
                    inserted_para = p
            else:
                # Search inside tables
                found_cell = None
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            if needle in cell.text.lower():
                                found_cell = cell
                if found_cell is None:
                    sys.exit(f"Error: anchor '{args.anchor}' not found in DOCX paragraphs or tables.")
                p = found_cell.add_paragraph()
                _set_alignment(p, args.align)
                p.add_run().add_picture(str(tmp_sig), width=width)
                inserted_para = p

        else:
            p = doc.add_paragraph()
            _set_alignment(p, args.align)
            p.add_run().add_picture(str(tmp_sig), width=width)
            inserted_para = p

        # Optional printed name, title, date below signature
        date_str = args.date_text or (datetime.date.today().strftime(args.date_format) if args.date else None)
        extras = [x for x in [args.name, args.title, date_str] if x]
        if extras and inserted_para is not None:
            curr = inserted_para
            for line in extras:
                curr = _insert_paragraph_before_or_after(curr, "after")
                _set_alignment(curr, args.align)
                curr.add_run(line)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(out_path))
        print(f"Saved signed DOCX: {out_path}")

        if args.export_pdf or args.render_preview:
            with tempfile.TemporaryDirectory() as tmp:
                pdf_tmp = convert_office_to_pdf(out_path, Path(tmp))
                if args.export_pdf:
                    pdf_out = Path(args.export_pdf).expanduser().resolve()
                    pdf_out.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(pdf_tmp, pdf_out)
                    print(f"Exported signed PDF: {pdf_out}")
                if args.render_preview:
                    pdf_doc = fitz.open(str(pdf_tmp))
                    page_idx = parse_page_spec(args.preview_page, len(pdf_doc))[0]
                    pdf_doc.close()
                    preview_path = Path(args.render_preview).expanduser().resolve()
                    render_pdf_page(pdf_tmp, page_idx, preview_path, dpi=150, grid=False)
                    print(f"Rendered preview: {preview_path}")
    finally:
        tmp_sig.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# SIGN XLSX
# ---------------------------------------------------------------------------
def cmd_sign_xlsx(args: argparse.Namespace) -> None:
    import openpyxl
    from openpyxl.drawing.image import Image as XLImage

    in_path = Path(args.input).expanduser().resolve()
    out_path = in_path if args.in_place else (Path(args.output).expanduser().resolve() if args.output else default_output_path(in_path))
    sig_path = resolve_sig_path(args.ink, args.sig_path)

    wb = openpyxl.load_workbook(str(in_path))
    ws = wb[args.sheet] if args.sheet else wb.active

    pil_img = load_signature_rgba(sig_path, opacity=args.opacity, rotation=args.rotation)
    aspect = pil_img.height / pil_img.width
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    buf.seek(0)

    xl_img = XLImage(buf)
    xl_img.width = args.width_px
    xl_img.height = int(args.width_px * aspect)
    ws.add_image(xl_img, args.cell)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    print(f"Saved signed XLSX: {out_path} (sheet='{ws.title}', cell={args.cell})")


# ---------------------------------------------------------------------------
# SIGN PPTX
# ---------------------------------------------------------------------------
def cmd_sign_pptx(args: argparse.Namespace) -> None:
    from pptx import Presentation
    from pptx.util import Inches

    in_path = Path(args.input).expanduser().resolve()
    out_path = in_path if args.in_place else (Path(args.output).expanduser().resolve() if args.output else default_output_path(in_path))
    sig_path = resolve_sig_path(args.ink, args.sig_path)

    prs = Presentation(str(in_path))
    slide_idx = parse_page_spec(args.slide, len(prs.slides))[0]
    slide = prs.slides[slide_idx]

    w_in = prs.slide_width.inches
    h_in = prs.slide_height.inches
    if args.norm:
        left = Inches(args.x * w_in)
        top = Inches(args.y * h_in)
        width = Inches(args.width * w_in)
    else:
        left = Inches(args.x)
        top = Inches(args.y)
        width = Inches(args.width)

    pil_img = load_signature_rgba(sig_path, opacity=args.opacity, rotation=args.rotation)
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    buf.seek(0)

    slide.shapes.add_picture(buf, left, top, width=width)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Saved signed PPTX: {out_path} (slide {slide_idx + 1})")


# ---------------------------------------------------------------------------
# SIGN IMAGE
# ---------------------------------------------------------------------------
def cmd_sign_image(args: argparse.Namespace) -> None:
    in_path = Path(args.input).expanduser().resolve()
    out_path = in_path if args.in_place else (Path(args.output).expanduser().resolve() if args.output else default_output_path(in_path))
    sig_path = resolve_sig_path(args.ink, args.sig_path)

    base = Image.open(in_path).convert("RGBA")
    sig = load_signature_rgba(sig_path, opacity=args.opacity, rotation=args.rotation)

    bw, bh = base.size
    target_w = int(args.width * bw) if args.norm else int(args.width)
    target_h = max(1, int(target_w * (sig.height / sig.width)))
    sig = sig.resize((target_w, target_h), Image.Resampling.LANCZOS)

    x = int(args.x * bw) if args.norm else int(args.x)
    y = int(args.y * bh) if args.norm else int(args.y)
    if args.anchor_bottom:
        y -= target_h

    base.alpha_composite(sig, dest=(x, y))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in {".jpg", ".jpeg"}:
        base.convert("RGB").save(str(out_path), quality=95)
    else:
        base.save(str(out_path))
    print(f"Saved signed image: {out_path} at px=({x}, {y}, {x + target_w}, {y + target_h})")


# ---------------------------------------------------------------------------
# EXTRACT SIGNATURE
# ---------------------------------------------------------------------------
def cmd_extract_signature(args: argparse.Namespace) -> None:
    src = Path(args.photo).expanduser().resolve()
    if not src.exists():
        sys.exit(f"Error: photo not found: {src}")

    img = Image.open(src).convert("RGB")
    arr = np.array(img, dtype=np.float32)

    paper_mask = (arr[:, :, 0] > 125) & (arr[:, :, 1] > 125) & ((arr[:, :, 2] - arr[:, :, 0]) < 25)
    if not np.any(paper_mask):
        paper_mask = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) > 140

    global_bg = np.median(arr[paper_mask], axis=0)
    paper_filled = arr.copy()
    paper_filled[~paper_mask] = global_bg
    bg_img = Image.fromarray(paper_filled.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=40))
    bg = np.array(bg_img, dtype=np.float32)

    rg_drop = ((bg[:, :, 0] - arr[:, :, 0]) + (bg[:, :, 1] - arr[:, :, 1])) / 2.0
    blue_boost = np.maximum(0.0, arr[:, :, 2] - np.minimum(arr[:, :, 0], arr[:, :, 1]) - 12.0)
    score = rg_drop + 0.5 * blue_boost

    alpha = np.clip((score - args.low) / (args.high - args.low), 0.0, 1.0)
    alpha = np.power(alpha, 0.9)
    alpha_u8 = (alpha * 255).astype(np.uint8)

    safe_a = np.maximum(alpha, 0.2)[..., None]
    fg = np.clip((arr - (1.0 - alpha[..., None]) * bg) / safe_a, 0, 255)
    ink_mask = alpha > 0.85
    median_ink = np.median(fg[ink_mask], axis=0) if np.any(ink_mask) else np.array([20.0, 20.0, 20.0])
    blend = np.clip((alpha - 0.2) / 0.5, 0.0, 1.0)[..., None]
    fg_clean = np.clip(blend * fg + (1.0 - blend) * median_ink, 0, 255).astype(np.uint8)

    rgba_color = np.dstack([fg_clean, alpha_u8])
    rgba_black = np.dstack([np.full_like(fg_clean, 20), alpha_u8])

    ys, xs = np.where(alpha_u8 > 15)
    if len(ys) == 0:
        sys.exit("Error: no ink strokes detected. Try lowering --low.")
    pad = 10
    y0, y1 = max(0, int(ys.min()) - pad), min(arr.shape[0], int(ys.max()) + pad + 1)
    x0, x1 = max(0, int(xs.min()) - pad), min(arr.shape[1], int(xs.max()) + pad + 1)

    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else RESOURCES_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.prefix
    p_blue = out_dir / f"{prefix}-blue.png"
    p_black = out_dir / f"{prefix}-black.png"
    Image.fromarray(rgba_color[y0:y1, x0:x1], "RGBA").save(str(p_blue))
    Image.fromarray(rgba_black[y0:y1, x0:x1], "RGBA").save(str(p_black))
    print(f"Extracted transparent signatures ({x1 - x0}x{y1 - y0}):\n  {p_blue}\n  {p_black}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Inspect and digitally sign PDF, DOCX, XLSX, PPTX, and image files.")
    sub = p.add_subparsers(dest="cmd", required=True)

    # inspect
    pi = sub.add_parser("inspect", help="Inspect document layout, search anchors, and render gridded previews.")
    pi.add_argument("file", help="Path to PDF, DOCX, XLSX, PPTX, or image.")
    pi.add_argument("--search", action="append", help="Custom anchor text to search for (repeatable).")
    pi.add_argument("--render-dir", help="Directory to save rendered page PNGs.")
    pi.add_argument("--pages", default="last", help="Pages to render (e.g. 'last', 'all', '1,3'). Default: last.")
    pi.add_argument("--grid", action="store_true", help="Overlay coordinate grid on rendered PNGs.")
    pi.add_argument("--dpi", type=int, default=150, help="Render DPI (default: 150).")
    pi.set_defaults(func=cmd_inspect)

    # sign-pdf
    pp = sub.add_parser("sign-pdf", help="Insert transparent signature (and optional date/name) into a PDF.")
    pp.add_argument("input", help="Input PDF path.")
    pp.add_argument("-o", "--output", help="Output PDF path (default: <stem>_signed.pdf).")
    pp.add_argument("--in-place", action="store_true", help="Overwrite input PDF in place.")
    pp.add_argument("--ink", choices=["blue", "black"], default="blue", help="Ink color (default: blue).")
    pp.add_argument("--sig-path", help="Custom transparent signature PNG path.")
    pp.add_argument("--page", default="last", help="Target page(s): 1-based index, 'last', 'all', or '1,3'.")
    pp.add_argument("--x", type=float, help="X coordinate (points, or 0..1 if --norm).")
    pp.add_argument("--y", type=float, help="Y coordinate (points, or 0..1 if --norm).")
    pp.add_argument("--width", type=float, help="Signature width (points, or 0..1 if --norm).")
    pp.add_argument("--norm", action="store_true", help="Interpret --x, --y, --width, --date-x, --date-y as 0..1 page fractions.")
    pp.add_argument("--anchor-bottom", action="store_true", help="Treat --y as the bottom baseline of the signature.")
    pp.add_argument("--anchor", help="Anchor text to place signature relative to.")
    pp.add_argument("--anchor-index", type=int, default=-1, help="Which match of --anchor to use (default: -1 = last).")
    pp.add_argument("--position", choices=["above", "below", "right", "on"], default="above", help="Placement relative to --anchor.")
    pp.add_argument("--dx", type=float, default=0.0, help="Horizontal fine-tune offset in points.")
    pp.add_argument("--dy", type=float, default=0.0, help="Vertical fine-tune offset in points.")
    pp.add_argument("--date", action="store_true", help="Add today's date.")
    pp.add_argument("--date-text", help="Explicit date string to insert.")
    pp.add_argument("--date-format", default="%Y-%m-%d", help="strftime format for --date (default: %%Y-%%m-%%d).")
    pp.add_argument("--date-anchor", help="Anchor text to place date next to.")
    pp.add_argument("--date-x", type=float, help="Explicit X for date.")
    pp.add_argument("--date-y", type=float, help="Explicit Y for date.")
    pp.add_argument("--name", help="Printed name below signature.")
    pp.add_argument("--title", help="Printed title below signature/name.")
    pp.add_argument("--font-size", type=float, default=10.5, help="Font size for date/name/title (default: 10.5).")
    pp.add_argument("--opacity", type=float, default=1.0, help="Signature opacity 0..1 (default: 1.0).")
    pp.add_argument("--rotation", type=float, default=0.0, help="Counter-clockwise rotation in degrees.")
    pp.add_argument("--flatten", action="store_true", help="Flatten output PDF pages to images.")
    pp.add_argument("--render-preview", help="Render signed page to this PNG path for visual verification.")
    pp.set_defaults(func=cmd_sign_pdf)

    # sign-docx
    pd = sub.add_parser("sign-docx", help="Insert transparent signature into a Word (.docx) document.")
    pd.add_argument("input", help="Input DOCX path.")
    pd.add_argument("-o", "--output", help="Output DOCX path (default: <stem>_signed.docx).")
    pd.add_argument("--in-place", action="store_true", help="Overwrite input DOCX in place.")
    pd.add_argument("--ink", choices=["blue", "black"], default="blue", help="Ink color (default: blue).")
    pd.add_argument("--sig-path", help="Custom transparent signature PNG path.")
    pd.add_argument("--placeholder", help="Replace exact placeholder string (e.g. '{{SIGNATURE}}').")
    pd.add_argument("--anchor", help="Anchor text in a paragraph or table cell.")
    pd.add_argument("--paragraph", type=int, help="0-based paragraph index.")
    pd.add_argument("--position", choices=["after", "before", "inline"], default="after", help="Placement relative to anchor/paragraph.")
    pd.add_argument("--table", type=int, help="0-based table index.")
    pd.add_argument("--row", type=int, default=0, help="0-based row index (with --table).")
    pd.add_argument("--col", type=int, default=0, help="0-based column index (with --table).")
    pd.add_argument("--width-inches", type=float, default=1.8, help="Signature width in inches (default: 1.8).")
    pd.add_argument("--align", choices=["left", "center", "right"], default="left", help="Horizontal alignment.")
    pd.add_argument("--date", action="store_true", help="Add today's date below signature.")
    pd.add_argument("--date-text", help="Explicit date string below signature.")
    pd.add_argument("--date-format", default="%Y-%m-%d", help="strftime format for --date.")
    pd.add_argument("--name", help="Printed name below signature.")
    pd.add_argument("--title", help="Printed title below signature.")
    pd.add_argument("--opacity", type=float, default=1.0, help="Signature opacity 0..1.")
    pd.add_argument("--rotation", type=float, default=0.0, help="Rotation in degrees.")
    pd.add_argument("--export-pdf", help="Also export signed document as PDF via LibreOffice.")
    pd.add_argument("--render-preview", help="Render signed page to PNG via LibreOffice for visual verification.")
    pd.add_argument("--preview-page", default="last", help="Page to render for --render-preview (default: last).")
    pd.set_defaults(func=cmd_sign_docx)

    # sign-xlsx
    px = sub.add_parser("sign-xlsx", help="Insert transparent signature into an Excel (.xlsx) workbook.")
    px.add_argument("input", help="Input XLSX path.")
    px.add_argument("-o", "--output", help="Output XLSX path.")
    px.add_argument("--in-place", action="store_true", help="Overwrite input XLSX.")
    px.add_argument("--sheet", help="Worksheet name (default: active sheet).")
    px.add_argument("--cell", required=True, help="Anchor cell coordinate (e.g. B24).")
    px.add_argument("--width-px", type=int, default=220, help="Signature width in pixels (default: 220).")
    px.add_argument("--ink", choices=["blue", "black"], default="blue")
    px.add_argument("--sig-path", help="Custom signature PNG path.")
    px.add_argument("--opacity", type=float, default=1.0)
    px.add_argument("--rotation", type=float, default=0.0)
    px.set_defaults(func=cmd_sign_xlsx)

    # sign-pptx
    pt = sub.add_parser("sign-pptx", help="Insert transparent signature into a PowerPoint (.pptx) deck.")
    pt.add_argument("input", help="Input PPTX path.")
    pt.add_argument("-o", "--output", help="Output PPTX path.")
    pt.add_argument("--in-place", action="store_true", help="Overwrite input PPTX.")
    pt.add_argument("--slide", default="last", help="1-based slide index or 'last'.")
    pt.add_argument("--x", type=float, required=True, help="X coordinate (inches, or 0..1 if --norm).")
    pt.add_argument("--y", type=float, required=True, help="Y coordinate (inches, or 0..1 if --norm).")
    pt.add_argument("--width", type=float, default=2.0, help="Width (inches, or 0..1 if --norm).")
    pt.add_argument("--norm", action="store_true", help="Interpret --x, --y, --width as 0..1 slide fractions.")
    pt.add_argument("--ink", choices=["blue", "black"], default="blue")
    pt.add_argument("--sig-path", help="Custom signature PNG path.")
    pt.add_argument("--opacity", type=float, default=1.0)
    pt.add_argument("--rotation", type=float, default=0.0)
    pt.set_defaults(func=cmd_sign_pptx)

    # sign-image
    pm = sub.add_parser("sign-image", help="Composite transparent signature onto a scanned image/form.")
    pm.add_argument("input", help="Input image path.")
    pm.add_argument("-o", "--output", help="Output image path.")
    pm.add_argument("--in-place", action="store_true", help="Overwrite input image.")
    pm.add_argument("--x", type=float, required=True, help="X coordinate (pixels, or 0..1 if --norm).")
    pm.add_argument("--y", type=float, required=True, help="Y coordinate (pixels, or 0..1 if --norm).")
    pm.add_argument("--width", type=float, default=0.25, help="Width (pixels, or 0..1 if --norm).")
    pm.add_argument("--norm", action="store_true", help="Interpret --x, --y, --width as 0..1 image fractions.")
    pm.add_argument("--anchor-bottom", action="store_true", help="Treat --y as bottom baseline of signature.")
    pm.add_argument("--ink", choices=["blue", "black"], default="blue")
    pm.add_argument("--sig-path", help="Custom signature PNG path.")
    pm.add_argument("--opacity", type=float, default=1.0)
    pm.add_argument("--rotation", type=float, default=0.0)
    pm.set_defaults(func=cmd_sign_image)

    # extract-signature
    pe = sub.add_parser("extract-signature", help="Extract clean transparent blue & black signature PNGs from a photo.")
    pe.add_argument("photo", help="Path to photo/scan of handwritten signature on light paper.")
    pe.add_argument("--out-dir", help="Output directory (default: skill resources/).")
    pe.add_argument("--prefix", default="signature", help="Filename prefix (default: signature).")
    pe.add_argument("--low", type=float, default=52.0, help="Background cutoff threshold (default: 52.0).")
    pe.add_argument("--high", type=float, default=115.0, help="Solid ink threshold (default: 115.0).")
    pe.set_defaults(func=cmd_extract_signature)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
