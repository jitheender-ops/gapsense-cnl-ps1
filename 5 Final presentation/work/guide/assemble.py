"""Merge part1-3.html into one judge guide (HTML -> PDF with headless Chrome).
Run: python3 assemble.py   (from anywhere)"""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
FINAL = HERE.parent.parent
HTML = HERE / "GapSense_Judge_Guide.html"
PDF = FINAL / "GapSense_Judge_Guide_Aurelius.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
* { box-sizing: border-box; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 10.3pt; line-height: 1.5; color: #111; }
h1 { font-size: 26pt; margin: 0 0 6pt; color: #1f3a8a; }
h2 { font-size: 16pt; color: #1f3a8a; border-bottom: 2px solid #1f3a8a; padding-bottom: 3pt; margin: 0 0 10pt; }
h3 { font-size: 12.5pt; color: #1f3a8a; margin: 14pt 0 5pt; break-after: avoid; }
h4 { font-size: 11pt; margin: 10pt 0 4pt; break-after: avoid; }
section { break-before: page; }
p { margin: 0 0 6pt; }
ul, ol { margin: 0 0 7pt 0; padding-left: 18pt; }
li { margin-bottom: 2pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9.3pt; break-inside: auto; }
th { background: #1f3a8a; color: #fff; text-align: left; padding: 4pt 5pt; }
td { border-bottom: 1px solid #d6dbe6; padding: 3.5pt 5pt; vertical-align: top; }
tr { break-inside: avoid; }
code { font-family: Menlo, monospace; font-size: 8.8pt; background: #f1f3f8; padding: 0 2pt; border-radius: 2pt; }
pre.formula { font-family: Menlo, monospace; font-size: 9.2pt; background: #f4f6fb; border-left: 3px solid #1f3a8a;
  padding: 6pt 8pt; white-space: pre-wrap; margin: 6pt 0 9pt; break-inside: avoid; }
.plain, .example, .say, .trap { padding: 6pt 9pt; margin: 7pt 0 9pt; border-radius: 4pt; break-inside: avoid; }
.plain { background: #e8eefc; border-left: 4px solid #1f3a8a; }
.example { background: #fff7e6; border-left: 4px solid #f59e0b; }
.say { background: #e9f7ef; border-left: 4px solid #15803d; }
.trap { background: #fdecec; border-left: 4px solid #b91c1c; }
.qa { margin: 5pt 0; padding: 5pt 8pt; border: 1px solid #d6dbe6; border-radius: 4pt; break-inside: avoid; }
.qa .q { font-weight: 700; color: #1f3a8a; margin-bottom: 2pt; }
.qa .a { margin: 0; }
.tag { font-size: 7pt; font-weight: 700; padding: 0.5pt 3pt; border-radius: 2pt; color: #fff; vertical-align: 1pt; white-space: nowrap; }
.tag.real { background: #15803d; } .tag.syn { background: #475569; } .tag.asm { background: #b45309; }
dl.glossary dt { font-weight: 700; color: #1f3a8a; margin-top: 5pt; }
dl.glossary dd { margin: 0 0 3pt 12pt; }
svg { max-width: 100%; height: auto; display: block; margin: 6pt auto 10pt; break-inside: avoid; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: center; }
.cover .sub { font-size: 13pt; color: #333; margin-bottom: 18pt; }
.cover .meta { font-size: 10pt; color: #555; }
.toc ol { padding-left: 16pt; } .toc li { margin: 3pt 0; } .toc a { color: #111; text-decoration: none; }
.legend span { margin-right: 10pt; }
.memo td:first-child { font-weight: 700; white-space: nowrap; }
"""

COVER = """
<div class="cover">
  <h1>GapSense: the judge guide</h1>
  <div class="sub">Everything about the prototype, step by step: what it does, how every number is computed,
  how we tested it, what it would earn, what is not built yet, and how to answer any question.</div>
  <div class="meta">Team Aurelius · Jitheender Manapuram (lead), Aditya Pallanti, Chharan Emandi, Kushal Emandi<br>
  Creative Newtech Ltd × E-Cell IIT Bombay · Problem Statement 1 · Final, 12–13 Dec 2026<br>
  Written 11 Dec 2026 from the code, the data and <code>work/facts.md</code> (after the 11 Dec bug fixes; 238 tests pass).</div>
  <p class="legend" style="margin-top:18pt">How to read the tags:
  <span><span class="tag real">REAL</span> public data or filings</span>
  <span><span class="tag syn">SYNTHETIC</span> our simulated CNL world</span>
  <span><span class="tag asm">ASSUMPTION</span> an input we chose</span></p>
  <p>Boxes: <span style="background:#e8eefc;padding:1pt 4pt">In plain words</span>
  <span style="background:#fff7e6;padding:1pt 4pt">Worked example</span>
  <span style="background:#e9f7ef;padding:1pt 4pt">Say to the judges</span>
  <span style="background:#fdecec;padding:1pt 4pt">Careful (don't overclaim)</span></p>
</div>
"""

MEMO = """
<section id="memo"><h2>The 20 numbers to know by heart</h2>
<div class="plain"><b>In plain words:</b> if you remember only one page, remember this one. Every number has its tag;
never move a number from one column to another (synthetic is never "real").</div>
<table class="memo"><thead><tr><th>Number</th><th>What it means</th></tr></thead><tbody>
<tr><td>33.2% vs 3.8%</td><td>CNL FY26 segment result as % of revenue: Brand Business vs Market Entry (boxes) <span class="tag real">REAL</span></td></tr>
<tr><td>98.4%</td><td>Division records joined to one account with no person involved (6,754 records: 5,733 GSTIN, 728 PAN, 187 probabilistic) <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>116 · 106</td><td>Pairs waiting for the data steward · records left unlinked <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>6 of 9</td><td>Andheri office owns 6 of the 9 surveillance components; missing cabling, AMC, monitoring <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>₹1,88,200 · ₹40,460</td><td>Andheri card value · est. gross profit; ₹1,046 a day; 2nd of 549 in seller s.rao's list <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>₹909 vs ₹31</td><td>Priority per day: ₹1 lakh cabling at 28% margin, 30 days vs ₹5 lakh box at 2%, 65 days (probability 1) <span class="tag asm">ASSUMPTION</span></td></tr>
<tr><td>9%</td><td>Cost of funds used to charge for cash tied up (management cites 8–9% vendor financing) <span class="tag asm">ASSUMPTION</span></td></tr>
<tr><td>4.21% → 8.62%</td><td>UCI public data: share of suggestions bought, best-sellers vs GapSense (EASE) = +105% (95% range +91% to +121%) <span class="tag real">REAL</span></td></tr>
<tr><td>+72%</td><td>Item-kNN alone on UCI (95% range +58% to +89%) <span class="tag real">REAL</span></td></tr>
<tr><td>29.8% → 46.6%</td><td>UCI customers (of 2,253 who bought something new) with ≥1 correct suggestion out of 10 <span class="tag real">REAL</span></td></tr>
<tr><td>+23%</td><td>Blind test: correct suggestions vs best-sellers (P@10 11.13% vs 9.02%; 95% range +18% to +29%) <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>58 / 88 / 100%</td><td>Planted "cameras then Honeywell cabling" pattern found: best-sellers / segment best-sellers / GapSense (78 accounts) <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>65 of 65</td><td>Planted 40+ camera sites with no AMC, all flagged <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>4,824</td><td>Cards escalated at T+7 when the clock moves 7 business days with no action (Solution Lead 382, sales head 4,442) <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>20% · 600</td><td>Randomised holdout: 600 of 3,000 accounts never see cards <span class="tag syn">SYNTHETIC</span></td></tr>
<tr><td>2,943 per arm</td><td>Detects 20% → 23% buying a new category at 5% significance, 80% power (50/50) <span class="tag asm">ASSUMPTION</span></td></tr>
<tr><td>≈9,200</td><td>In-scope accounts needed with the 80/20 split (1,840 held out, 7,358 treated) <span class="tag asm">ASSUMPTION</span></td></tr>
<tr><td>₹1.15 Cr</td><td>Base case annual profit after ₹0.8 Cr running cost (5% lift); annuity line ₹0.64 Cr of it <span class="tag asm">ASSUMPTION</span></td></tr>
<tr><td>−₹0.61 Cr</td><td>Worst case (2% lift, all of it enterprise box sales at 2.5% margin, only 100 annuity contracts) <span class="tag asm">ASSUMPTION</span></td></tr>
<tr><td>≈₹0.9 Cr</td><td>Committed cost if stopped at month 6 (build ₹0.5 Cr midpoint + 6 months' running ₹0.4 Cr) — never "maximum loss" <span class="tag asm">ASSUMPTION</span></td></tr>
</tbody></table></section>
"""


def build():
    parts = [(HERE / f"part{i}.html").read_text() for i in (1, 2, 3)]
    body = MEMO + "\n".join(parts)
    toc, n = [], 0

    def anchor(m):
        nonlocal n
        n += 1
        title = re.sub(r"<[^>]+>", "", m.group(2))
        toc.append(f'<li><a href="#s{n}">{title}</a></li>')
        return f'{m.group(1)} id="s{n}"><h2>{m.group(2)}</h2>'

    body = re.sub(r'(<section)[^>]*>\s*<h2>(.*?)</h2>', anchor, body, flags=re.S)
    toc_html = '<section class="toc"><h2>Contents</h2><ol>' + "".join(toc) + "</ol></section>"
    HTML.write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>GapSense judge guide</title>'
                    f"<style>{CSS}</style></head><body>{COVER}{toc_html}{body}</body></html>")
    PDF.unlink(missing_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", HTML.as_uri()], check=True, capture_output=True)
    print("wrote", PDF)


if __name__ == "__main__":
    build()
