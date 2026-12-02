# -*- coding: utf-8 -*-
import re, html, zipfile
from pathlib import Path
BASE = Path(__file__).resolve().parent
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
    raw = html.escape(s)
    raw = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', raw)
    # Leave no unmatched Markdown emphasis markers in the reader output.
    return raw.replace('**', '')

def md_to_html(md):
    out, buf = [], []
    def flush():
        if buf:
            raw = md_inline(' '.join(buf))
            out.append('<p>' + raw + '</p>'); buf.clear()
    for raw in md.split(chr(10)):
        l = raw.rstrip()
        if not l.strip(): flush(); continue
        if l.strip() == '**': flush(); continue
        if l.strip() == '---': flush(); out.append('<hr/>'); continue
        if l.startswith('## '): flush(); out.append('<h2>' + html.escape(l[3:]) + '</h2>')
        elif l.startswith('# '): flush(); out.append('<h1>' + html.escape(l[2:]) + '</h1>')
        elif l.startswith('> '):
            flush()
            raw2 = md_inline(l[2:])
            out.append('<p class="note">' + raw2 + '</p>')
        else: buf.append(l.strip())
    flush()
    return chr(10).join(out)

CSS = '''@charset "UTF-8";
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0 1em;
  font-family: serif;
  line-height: 1.78;
  text-align: justify;
  text-justify: inter-ideograph;
  word-break: normal;
  overflow-wrap: break-word;
}
p {
  margin: 0 0 .55em;
  text-indent: 2em;
  orphans: 2;
  widows: 2;
}
h1, h2 {
  font-family: sans-serif;
  line-height: 1.45;
  text-indent: 0;
  overflow-wrap: anywhere;
  break-after: avoid;
  page-break-after: avoid;
}
h1 { font-size: 1.3em; margin: 1.6em 0 .9em; text-wrap: balance; }
h2 { font-size: 1.12em; margin: 1.55em 0 .55em; }
h1 + p, h2 + p { text-indent: 0; }
p.note {
  margin: 1em 1em 1.1em;
  padding: .15em 0 .15em 1em;
  border-left: 2px solid #b49463;
  color: #59544d;
  font-size: .92em;
  line-height: 1.65;
  text-indent: 0;
}
hr {
  height: 0;
  margin: 1.35em 0;
  border: 0;
  border-top: 1px solid #d6c8b1;
  break-inside: avoid;
  page-break-inside: avoid;
}
body.part-opening {
  break-before: page;
  page-break-before: always;
  padding-top: 12vh;
}
body.part-opening h1 {
  margin: 0 0 1.8em;
  font-size: 1.8em;
}
body.cover {
  margin: 0;
  padding: 0;
  text-align: center;
}
body.cover > div {
  display: flex;
  min-height: 100vh;
  align-items: center;
  justify-content: center;
}
body.cover img {
  display: block;
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: 100vh;
  margin: 0 auto;
  object-fit: contain;
}
nav h1 { margin: 1.4em 0 1em; }
nav ol { margin: 0; padding: 0; list-style: none; }
nav ol ol {
  margin: .25em 0 .6em 1em;
  padding-left: .8em;
  border-left: 1px solid #d6c8b1;
}
nav li { margin: .35em 0; }
nav a {
  display: block;
  color: inherit;
  line-height: 1.5;
  overflow-wrap: anywhere;
  text-decoration: none;
}
nav > ol > li > a { font-weight: 600; }
'''

files = sorted(NOV.glob('*.md'))
secs = []
for f in files:
    md = f.read_text(encoding='utf-8').strip()
    title = next((l[2:].strip() for l in md.split(chr(10)) if l.startswith('# ')), f.stem)
    body_class = ' class="part-opening"' if f.stem.split('_', 1)[0] in {'02', '07', '11', '17'} else ''
    doc = ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" '
      'lang="zh-CN" xml:lang="zh-CN"><head><meta charset="utf-8"/><title>%s</title>'
      '<link rel="stylesheet" type="text/css" href="style.css"/></head><body%s>%s</body></html>'
      % (html.escape(title), body_class, md_to_html(md)))
    secs.append((f.stem.split('_')[0], title, doc))

manifest = chr(10).join('<item id="s%s" href="s%s.xhtml" media-type="application/xhtml+xml"/>' % (i, i) for i, _, _ in secs)
spine = chr(10).join('<itemref idref="s%s"/>' % i for i, _, _ in secs)
part_ids = {'02', '07', '11', '17'}
nav_nodes = []
current_part = None
for i, title, _ in secs:
    node = {'id': i, 'title': title, 'children': []}
    if i in part_ids:
        nav_nodes.append(node)
        current_part = node
    elif i in {'01', '22', '23', '24'} or current_part is None:
        nav_nodes.append(node)
        current_part = None
    else:
        current_part['children'].append(node)

def make_nav(nodes):
    entries = []
    for node in nodes:
        children = '<ol>' + make_nav(node['children']) + '</ol>' if node['children'] else ''
        entries.append('<li><a href="s%s.xhtml">%s</a>%s</li>' %
                       (node['id'], html.escape(node['title']), children))
    return chr(10).join(entries)

nav = make_nav(nav_nodes)
nav_serial = [0]
def make_ncx(nodes):
    entries = []
    for node in nodes:
        nav_serial[0] += 1
        n = nav_serial[0]
        children = make_ncx(node['children'])
        entries.append('<navPoint id="np%d" playOrder="%d"><navLabel><text>%s</text></navLabel>'
                       '<content src="s%s.xhtml"/>%s</navPoint>' %
                       (n, n + 1, html.escape(node['title']), node['id'], children))
    return chr(10).join(entries)

nps = make_ncx(nav_nodes)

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
 'xmlns:epub="http://www.idpf.org/2007/ops" lang="zh-CN" xml:lang="zh-CN"><head><meta charset="utf-8"/><title>目录</title>'
 '<link rel="stylesheet" type="text/css" href="style.css"/></head>'
 '<body><nav epub:type="toc"><h1>目录</h1><ol>' + nav + '</ol></nav></body></html>')
ncx = ('<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="zh-CN">'
 '<head><meta name="dtb:uid" content="urn:uuid:%s"/><meta name="dtb:depth" content="2"/></head>'
  % BOOK_UUID +
 '<docTitle><text>%s</text></docTitle><navMap><navPoint id="np0" playOrder="1"><navLabel><text>封面</text></navLabel>'
 '<content src="cover.xhtml"/></navPoint>%s</navMap></ncx>') % (TITLE, nps)
cont = ('<?xml version="1.0" encoding="utf-8"?><container version="1.0" '
 'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
 '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
cov = ('<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" '
 'xmlns:epub="http://www.idpf.org/2007/ops" lang="zh-CN" xml:lang="zh-CN">'
 '<head><meta charset="utf-8"/><title>封面</title><link rel="stylesheet" type="text/css" href="style.css"/></head>'
 '<body class="cover" epub:type="cover"><div><img src="cover.jpg" alt="《喧嚣之后》封面：散场后的室内体育馆"/></div></body></html>')

out = BASE / '喧嚣之后.epub'
tmp_out = BASE / '.喧嚣之后.building.epub'
with zipfile.ZipFile(tmp_out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=8) as z:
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
tmp_out.replace(out)
tot = sum(len(re.findall('[\u4e00-\u9fff]', (NOV / f.name).read_text(encoding='utf-8'))) for f in files)
print('EPUB', round(out.stat().st_size/1024), 'KB', len(secs), 'chapters', tot, 'hanzi')
