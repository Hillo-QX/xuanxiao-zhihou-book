# -*- coding: utf-8 -*-
import glob, re
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
BASE = Path('/Users/hillo/Documents/deepseek-harness/default-workspace/文娱2')
ZH = BASE / 'zh'
TITLE = '热闹之后：国家、资本与一场演出'
SUB = '中国特色国家资本主义如何实际运作——以文娱为观察窗口'
d = Document()
p0 = d.add_paragraph(); p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p0.add_run(TITLE); r.bold = True; r.font.size = Pt(28)
p1 = d.add_paragraph(); p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p1.add_run(SUB).font.size = Pt(13)
p2 = d.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.add_run('观复知几').font.size = Pt(12)
d.add_page_break()
for f in sorted(ZH.glob('*.md')):
    for raw in f.read_text(encoding='utf-8').split(chr(10)):
        s = raw.strip()
        if not s: continue
        if s.startswith('# '):
            h = d.add_paragraph(); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rr = h.add_run(s[2:]); rr.bold = True; rr.font.size = Pt(17)
            continue
        if s.startswith('## '):
            h2 = d.add_paragraph(); rr = h2.add_run(s[3:]); rr.bold = True; rr.font.size = Pt(13)
            continue
        if s == '---':
            d.add_paragraph('＊'); continue
        d.add_paragraph(re.sub(r'\*\*(.+?)\*\*', r'\1', s))
    d.add_page_break()
cp = d.core_properties
cp.author = '观复知几'; cp.last_modified_by = '观复知几'; cp.title = TITLE
out = BASE / '热闹之后_国家资本与一场演出.docx'
d.save(str(out))
print('DOCX', round(out.stat().st_size/1024), 'KB')
