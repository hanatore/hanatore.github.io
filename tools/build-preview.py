#!/usr/bin/env python3
"""toreca-navi を1ファイルのプレビュー用HTMLにまとめる。
   index.html + styles.css + app.js + data.json → dist/preview.html
   （GitHub Pages / Cloudflare Pages に上げる場合は index.html 等をそのまま使う）
"""
import json, pathlib, re

BASE = pathlib.Path(__file__).resolve().parent.parent
html = (BASE / 'index.html').read_text(encoding='utf-8')
css = (BASE / 'styles.css').read_text(encoding='utf-8')
js = (BASE / 'app.js').read_text(encoding='utf-8')
data = json.loads((BASE / 'data.json').read_text(encoding='utf-8'))

html = re.sub(r'<link rel="stylesheet" href="styles\.css[^"]*">', lambda m: '<style>\n' + css + '\n</style>', html)
embed = (
    '<script>\nwindow.__DATA__ = ' + json.dumps(data, ensure_ascii=False) + ';\n'
    'window.fetch = function () { return Promise.resolve({ ok: true, status: 200, json: function () { return Promise.resolve(window.__DATA__); } }); };\n'
    '</script>\n<script>\n' + js + '\n</script>'
)
html = re.sub(r'<script src="app\.js[^"]*"></script>', lambda m: embed, html)

out = BASE / 'dist'
out.mkdir(exist_ok=True)
(out / 'preview.html').write_text(html, encoding='utf-8')
print('wrote', out / 'preview.html', len(html), 'bytes')
