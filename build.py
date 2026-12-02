# -*- coding: utf-8 -*-
import glob, re, html, zipfile
from pathlib import Path
BASE = Path('/Users/hillo/Documents/deepseek-harness/default-workspace/文娱2')
NOV = BASE / 'zh'
TITLE = '喧嚣之后：文娱、文旅与国家资本'

import uuid as _uuid, datetime as _dt
# 稳定 UUID（同一本书），但每次构建更新 modified 时间戳，让阅读器重新读取
BOOK_UUID = _uuid.uuid5(_uuid.NAMESPACE_URL, 'xuanxiao-zhihou/wenju').hex
BOOK_UUID = f"{BOOK_UUID[:8]}-{BOOK_UUID[8:12]}-{BOOK_UUID[12:16]}-{BOOK_UUID[16:20]}-{BOOK_UUID[20:]}"
MODIFIED = _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
SUB = '中国特色国家资本主义如何实际运作——以文娱为观察窗口'
AUTHOR = '观复知几'

def md_inline(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)

def md_to_html(md):
    out, buf = [], []
    def flush():
        if buf:
            raw = html.escape(' '.join(buf))
            raw = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', raw)
            out.append('<p>' + raw + '</p>'); buf.clear()
    for raw in md.split(chr(10)):
        l = raw.rstrip()
        if not l.strip(): flush(); continue
        if l.strip() == '---': flush(); out.append('<hr/>'); continue
        if l.startswith('## '): flush(); out.append('<h2>' + html.escape(l[3:]) + '</h2>')
        elif l.startswith('# '): flush(); out.append('<h1>' + html.escape(l[2:]) + '</h1>')
        elif l.startswith('> '):
            flush()
            raw2 = html.escape(l[2:])
            raw2 = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', raw2)
            out.append('<p class="note">' + raw2 + '</p>')
        else: buf.append(l.strip())
    flush()
    return chr(10).join(out)

CSS = ('body{font-family:"Songti SC",serif;line-height:1.9;margin:0 1.4em;text-align:justify}'
 'h1{font-family:"Heiti SC",sans-serif;font-size:1.5em;margin:2em 0 1em}'
 'h2{font-family:"Heiti SC",sans-serif;font-size:1.15em;margin:1.6em 0 .6em}'
 'p{margin:0 0 .55em}p.note{color:#555;font-size:.92em}'
 'hr{border:0;height:1px;background:#ccc;margin:1.4em 0}.cover img{width:100%}')

files = sorted(NOV.glob('*.md'))
secs = []
for f in files:
    md = f.read_text(encoding='utf-8').strip()
    title = next((l[2:].strip() for l in md.split(chr(10)) if l.startswith('# ')), f.stem)
    doc = ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" '
      'xml:lang="zh-CN"><head><meta charset="utf-8"/><title>%s</title>'
      '<link rel="stylesheet" type="text/css" href="style.css"/></head><body>%s</body></html>'
      % (html.escape(title), md_to_html(md)))
    secs.append((f.stem.split('_')[0], title, doc))

manifest = chr(10).join('<item id="s%s" href="s%s.xhtml" media-type="application/xhtml+xml"/>' % (i, i) for i, _, _ in secs)
spine = chr(10).join('<itemref idref="s%s"/>' % i for i, _, _ in secs)
nav = chr(10).join('<li><a href="s%s.xhtml">%s</a></li>' % (i, html.escape(t)) for i, t, _ in secs)
nps = chr(10).join('<navPoint id="np%d" playOrder="%d"><navLabel><text>%s</text></navLabel><content src="s%s.xhtml"/></navPoint>'
  % (k, k + 2, html.escape(t), i) for k, (i, t, _) in enumerate(secs))

opf = (f'<?xml version="1.0" encoding="utf-8"?>'
 f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bid" xml:lang="zh-CN">'
 f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bid">urn:uuid:{BOOK_UUID}</dc:identifier>'
 f'<dc:title>{TITLE}</dc:title><dc:creator>{AUTHOR}</dc:creator><dc:language>zh-CN</dc:language>'
 f'<dc:description>{SUB}</dc:description>'
 f'<meta property="dcterms:modified">{MODIFIED}</meta><meta name="cover" content="cover-image"/></metadata>'
 '<manifest><item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
 '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
 '<item id="css" href="style.css" media-type="text/css"/>'
 '<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>'
 '<item id="cover-image" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>'
 + manifest + '</manifest><spine toc="ncx"><itemref idref="cover"/>' + spine + '</spine></package>')
navdoc = ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" '
 'xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="zh-CN"><head><meta charset="utf-8"/><title>目录</title></head>'
 '<body><nav epub:type="toc"><h1>目录</h1><ol>' + nav + '</ol></nav></body></html>')
ncx = ('<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="zh-CN">'
 '<head><meta name="dtb:uid" content="urn:uuid:%s"/><meta name="dtb:depth" content="1"/></head>'
  % BOOK_UUID +
 '<docTitle><text>%s</text></docTitle><navMap><navPoint id="np0" playOrder="1"><navLabel><text>封面</text></navLabel>'
 '<content src="cover.xhtml"/></navPoint>%s</navMap></ncx>') % (TITLE, nps)
cont = ('<?xml version="1.0" encoding="utf-8"?><container version="1.0" '
 'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
 '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
cov = ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN">'
 '<head><meta charset="utf-8"/><title>封面</title><link rel="stylesheet" type="text/css" href="style.css"/></head>'
 '<body class="cover"><div><img src="cover.jpg" alt="封面"/></div></body></html>')

out = BASE / '喧嚣之后.epub'
if out.exists(): out.unlink()
with zipfile.ZipFile(out, 'w') as z:
    z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
    z.writestr('META-INF/container.xml', cont)
    z.writestr('OEBPS/content.opf', opf)
    z.writestr('OEBPS/toc.ncx', ncx)
    z.writestr('OEBPS/nav.xhtml', navdoc)
    z.writestr('OEBPS/style.css', CSS)
    z.writestr('OEBPS/cover.xhtml', cov)
    cover = BASE / 'cover.jpg'
    if cover.exists(): z.write(str(cover), 'OEBPS/cover.jpg')
    for i, _, doc in secs: z.writestr('OEBPS/s%s.xhtml' % i, doc)
tot = sum(len(re.findall('[\u4e00-\u9fff]', (NOV / f.name).read_text(encoding='utf-8'))) for f in files)
print('EPUB', round(out.stat().st_size/1024), 'KB', len(secs), 'chapters', tot, 'hanzi')
