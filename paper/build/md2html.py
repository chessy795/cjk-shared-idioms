import sys, os
from markdown_it import MarkdownIt
src, dst = sys.argv[1], sys.argv[2]
md = MarkdownIt('commonmark').enable('table')
body = md.render(open(src, encoding='utf-8').read())
figdir = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(src), 'fig')).replace(os.sep, '/') + '/'
body = body.replace('src="fig/', 'src="' + figdir)
css = """@page{size:A4;margin:22mm 20mm}
body{font-family:'Times New Roman','Noto Serif CJK SC','Yu Mincho','Malgun Gothic',serif;font-size:10.5pt;line-height:1.45;color:#111}
h1{font-size:17pt;text-align:center;margin:0 0 6pt} h2{font-size:13pt;margin:16pt 0 5pt} h3{font-size:11pt;margin:11pt 0 4pt}
p{margin:0 0 6pt;text-align:justify} table{border-collapse:collapse;margin:6pt auto;font-size:8.5pt;page-break-inside:avoid}
th,td{border-top:1px solid #999;border-bottom:1px solid #999;padding:2pt 5pt} th{background:#f2f2f2}
img{max-width:100%;display:block;margin:6pt auto;page-break-inside:avoid} code{font-size:9pt}
li{margin-bottom:3pt}"""
open(dst, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shared on Paper, Apart in Speech</title><style>{css}</style></head><body>{body}</body></html>')
