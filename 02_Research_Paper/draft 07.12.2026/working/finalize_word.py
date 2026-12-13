"""Open the built .docx in Word, update the table of contents and page fields, save, and export a PDF."""
import os, sys, win32com.client as win32
p = os.path.abspath(sys.argv[1])
w = win32.DispatchEx("Word.Application"); w.Visible = False
try:
    d = w.Documents.Open(p)
    for tb in d.Tables:
        if tb.Rows.Count > 1 and tb.Columns.Count > 1 and tb.Borders.Enable:
            tb.AutoFitBehavior(1)   # fit to contents
            tb.AutoFitBehavior(2)   # then to page width
    for i in range(1, d.TablesOfContents.Count + 1):
        d.TablesOfContents(i).Update()
    d.Fields.Update()
    d.Save()
    d.ExportAsFixedFormat(os.path.splitext(p)[0] + ".pdf", 17)
    print("pages", d.ComputeStatistics(2))
    d.Close(False)
finally:
    w.Quit()
