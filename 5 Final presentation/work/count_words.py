"""Per-slide on-slide word count (tokens with a letter or digit; excludes tracker, footer, source lines,
screen labels and slide numbers; includes chart category labels) and speaker-notes word count."""
import re, sys
from pptx import Presentation
p = Presentation(sys.argv[1])
TRACK = {"1 Model the data", "2 Detect", "3 Capture & route", "4 Prototype", "5 Prove it works"}
SKIP = ("Source:", "Synthetic CNL world", "Sizing:", "Assumptions:", "Prototype screen", "Team Aurelius · GapSense")
tot = 0
for i, s in enumerate(p.slides, 1):
    texts = []
    for sh in s.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if t and t not in TRACK and not t.startswith(SKIP) and not re.fullmatch(r"\d+", t):
                texts.append(t)
        if sh.has_chart:
            texts += [str(c) for c in sh.chart.plots[0].categories]
    w = [x for x in " ".join(texts).split() if re.search(r"[A-Za-z0-9]", x)]
    n = len(s.notes_slide.notes_text_frame.text.split()) if s.has_notes_slide else 0
    tot += n
    print(f"slide {i:2}: on-slide {len(w):3} words · notes {n}")
print("notes total", tot)
