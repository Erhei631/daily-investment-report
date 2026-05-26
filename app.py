from __future__ import annotations

import os
from pathlib import Path
from flask import Flask, render_template_string, abort

REPORT_DIR = Path("reports")
app = Flask(__name__)

INDEX_TEMPLATE = """
<!doctype html><html lang="zh-CN"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>每日投资日报</title>
<style>
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;margin:2rem auto;max-width:1080px;line-height:1.6;padding:0 1rem;background:#f8fafc}
h1{margin-bottom:.5rem}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.card{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:12px}
a{color:#0b57d0;text-decoration:none}
a:hover{text-decoration:underline}
</style></head>
<body>
<h1>📊 每日投资日报中心</h1>
<p>覆盖：BTC / 黄金 / 国产芯片。先运行 <code>python report_generator.py</code> 生成日报。</p>
<div class="grid">
  <div class="card"><b>今日总览</b><p>看最新一份日报中的 1) 今日总览。</p></div>
  <div class="card"><b>价格卡片</b><p>看 2) 价格卡片（当前价、日涨跌、7日、30日）。</p></div>
  <div class="card"><b>驱动因素</b><p>看 3) 驱动因素（美元、美债、汇率、行业）。</p></div>
  <div class="card"><b>今日事件 + AI摘要</b><p>看 4) 今日事件 和 5) AI摘要。</p></div>
</div>
<h2>历史日报</h2><ul>
{% for f in files %}<li><a href="/report/{{ f }}">{{ f }}</a></li>{% else %}<li>暂无日报</li>{% endfor %}
</ul></body></html>
"""

REPORT_TEMPLATE = """
<!doctype html><html lang="zh-CN"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{{ name }}</title><style>body{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;margin:2rem auto;max-width:980px;line-height:1.7;padding:0 1rem}pre{white-space:pre-wrap}a{color:#0b57d0}</style>
</head><body><p><a href="/">← 返回列表</a></p><h2>{{ name }}</h2><pre>{{ content }}</pre></body></html>
"""


@app.route("/")
def index() -> str:
    files = sorted([p.name for p in REPORT_DIR.glob("*.md")], reverse=True)
    return render_template_string(INDEX_TEMPLATE, files=files)


@app.route("/report/<name>")
def report(name: str) -> str:
    path = REPORT_DIR / name
    if not path.exists() or path.suffix != ".md":
        abort(404)
    return render_template_string(REPORT_TEMPLATE, name=name, content=path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
