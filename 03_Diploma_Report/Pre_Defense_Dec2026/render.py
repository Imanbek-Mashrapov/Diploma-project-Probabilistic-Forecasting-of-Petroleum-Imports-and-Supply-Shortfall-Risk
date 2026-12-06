"""Render a .pptx (PowerPoint) or .docx (Word) to PDF and PNG pages for visual QA. Windows + Office."""
import os, sys, win32com.client as win32, pymupdf
path = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
pdf = os.path.join(out, os.path.splitext(os.path.basename(path))[0] + ".pdf")
if path.endswith(".pptx"):
    app = win32.DispatchEx("PowerPoint.Application")
    try:
        pr = app.Presentations.Open(path, WithWindow=False); pr.SaveAs(pdf, 32); pr.Close()
    finally:
        app.Quit()
else:
    app = win32.DispatchEx("Word.Application"); app.Visible = False
    try:
        d = app.Documents.Open(path, ReadOnly=True); d.SaveAs(pdf, FileFormat=17); d.Close(False)
    finally:
        app.Quit()
d = pymupdf.open(pdf); pre = sys.argv[3] if len(sys.argv) > 3 else "p"
for i, p in enumerate(d):
    p.get_pixmap(dpi=int(sys.argv[4]) if len(sys.argv) > 4 else 80).save(f"{out}/{pre}{i+1:02d}.png")
print(len(d), pdf)
