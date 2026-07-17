#!/usr/bin/env python3
"""Extract a representative figure (thumbnail) from each paper PDF.

The page already references images at assets/<slug>.png (with a .jpg fallback).
This script reads PDFs from ./papers/ named by slug and writes the first/largest
embedded figure into ./assets/<slug>.png, so it shows up on the page automatically.

Steps:
  1. Drop your paper PDFs into  ./papers/  with these exact names:
       seqpose.pdf        -> SeqPose (IJCAI 2025)
       geo6d.pdf          -> Geo6D (IEEE TMM 2025)
       zeropose.pdf       -> ZeroPose (IEEE TCSVT 2024)
       cpnet.pdf          -> CPNet (ECAI 2024)
       uni6dv2.pdf        -> Uni6Dv2 (AISTATS 2023)
       sspt.pdf           -> Self-Supervised Pre-training (NeurIPS W 2022)
       hcdmask.pdf        -> HCD-Mask (IEEE ICIT 2022)
       uav-multiscale.pdf -> Multi-Scale Object Detection (Neurocomputing 2021)
       uav-learning.pdf   -> Learning-Based Object Detection (IEEE INDIN 2019)
  2. Run:   python3 extract_first_fig.py
  3. Done — images appear in assets/ and on the page.
     (You can also just drop your own teaser PNG/JPG into assets/ with the same name.)
"""
import os
import sys

try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("PyMuPDF not installed. Run:  pip install PyMuPDF")

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERS = os.path.join(HERE, "papers")
ASSETS = os.path.join(HERE, "assets")


def save(pix, out):
    """Save a fitz Pixmap as a normal RGB PNG."""
    if pix.alpha:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    if pix.colorspace and pix.colorspace.n not in (1, 3):
        pix = fitz.Pixmap(fitz.csRGB, pix)
    pix.save(out)


def best_image(doc, max_pages=5):
    """Largest embedded raster image in the first pages (often the teaser / Fig.1)."""
    best = None
    for pno in range(min(max_pages, doc.page_count)):
        for img in doc[pno].get_images(full=True):
            try:
                pix = fitz.Pixmap(doc, img[0])
            except Exception:
                continue
            area = pix.width * pix.height
            if area < 50000:  # skip tiny logos / icons
                continue
            if best is None or area > best[0]:
                best = (area, pix)
    return best[1] if best else None


def main():
    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(PAPERS, exist_ok=True)
    pdfs = sorted(f for f in os.listdir(PAPERS) if f.lower().endswith(".pdf"))
    if not pdfs:
        print("No PDFs in", PAPERS)
        print("Add files like seqpose.pdf, geo6d.pdf, ... then re-run.")
        return
    for fn in pdfs:
        slug = os.path.splitext(fn)[0]
        try:
            doc = fitz.open(os.path.join(PAPERS, fn))
        except Exception as e:
            print(f"  ! {fn}: cannot open ({e})")
            continue
        pix = best_image(doc)
        out = os.path.join(ASSETS, slug + ".png")
        if pix is None:  # fallback: render page 2 as a thumbnail
            page = doc[min(1, doc.page_count - 1)]
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        try:
            save(pix, out)
            print(f"  + {fn} -> assets/{slug}.png  ({pix.width}x{pix.height})")
        except Exception as e:
            print(f"  ! {fn}: save failed ({e})")
        doc.close()


if __name__ == "__main__":
    main()
