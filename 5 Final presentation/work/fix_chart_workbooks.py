"""Replace pptxgenjs's embedded chart workbooks with clean openpyxl ones built from each chart's
cached data. Keynote refuses to draw a chart whose embedded .xlsx it cannot read (pptxgenjs's),
while PowerPoint keeps the chart editable either way. Usage: python fix_chart_workbooks.py deck.pptx"""
import io, os, re, sys, zipfile
from lxml import etree
from openpyxl import Workbook

NS = {"c": "http://schemas.openxmlformats.org/drawingml/2006/chart"}
deck = sys.argv[1]
zin = zipfile.ZipFile(deck)
names = zin.namelist()
target = {}  # embedding path -> workbook bytes
for n in names:
    m = re.match(r"ppt/charts/(chart\d+)\.xml$", n)
    if not m:
        continue
    x = etree.fromstring(zin.read(n))
    rels = zin.read(f"ppt/charts/_rels/{m.group(1)}.xml.rels").decode()
    emb = "ppt/embeddings/" + re.search(r'Target="\.\./embeddings/([^"]+)"', rels).group(1)
    wb = Workbook(); ws = wb.active; ws.title = "Sheet1"
    for j, ser in enumerate(x.iterfind(".//c:ser", NS)):
        name = ser.findtext(".//c:tx//c:v", namespaces=NS)
        cats = [p.findtext("c:v", namespaces=NS) for p in ser.iterfind(".//c:cat//c:pt", NS)]
        vals = [float(p.findtext("c:v", namespaces=NS)) for p in ser.iterfind(".//c:val//c:pt", NS)]
        ws.cell(1, j + 2, name)
        for i, (c, v) in enumerate(zip(cats, vals)):
            ws.cell(i + 2, 1, c); ws.cell(i + 2, j + 2, v)
    buf = io.BytesIO(); wb.save(buf); target[emb] = buf.getvalue()
tmp = deck + ".tmp"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        zout.writestr(it, target.get(it.filename, zin.read(it.filename)))
zin.close(); os.replace(tmp, deck)
assert target, "no charts found"
print(f"rewrote {len(target)} chart workbooks")
