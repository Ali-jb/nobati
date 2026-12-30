"""Refresh the pictures of components and screens, and both PDFs. Needs Chromium and the Python "markdown" package."""
import re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import markdown

HERE = Path(__file__).resolve().parent
CSS = """
@page{size:A4;margin:16mm 16mm 18mm;@bottom-center{content:counter(page);font:10px Vazirmatn;color:#3c6260}}
*{box-sizing:border-box;-webkit-print-color-adjust:exact}
body{margin:0;color:var(--ink);font:13px/1.65 var(--font-body)}
.top{background:var(--teal);border-radius:20px;padding:26px 30px;display:flex;align-items:center;justify-content:space-between;color:#fff;margin-bottom:22px}
.top h1{font:800 32px/1.2 var(--font-heading);margin:0}.top img{height:84px;margin:0}
h2{font:800 21px/1.35 var(--font-heading);color:var(--teal);margin:24px 0 8px;break-after:avoid}
p,ul,ol{margin:0 0 10px}ul,ol{padding-left:20px}li{margin-bottom:4px}a{color:var(--teal)}
p:has(+table),p:has(+ul){break-after:avoid}
table{width:100%;border-collapse:collapse;margin:6px 0 14px;font-size:12px}tr{break-inside:avoid}
th{text-align:left;background:var(--mist)}th,td{padding:6px 9px;border-bottom:1px solid var(--line);vertical-align:top}
code{font:11.5px ui-monospace,monospace;background:var(--mist);border-radius:4px;padding:1px 4px}
.sw{display:inline-block;width:13px;height:13px;border-radius:4px;vertical-align:-2px;margin-right:6px;box-shadow:inset 0 0 0 1px #0c333133}
img{display:block;max-width:100%;max-height:112mm;margin:8px auto 14px}img[src$="components.png"]{max-height:240mm}p:has(+p>img){break-after:avoid}
"""

def chrome(*args):
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(["chromium", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        f"--user-data-dir={profile}", *args], check=True, timeout=60, stderr=subprocess.DEVNULL)

def pdf(name):
    html = markdown.markdown((HERE / f"{name}.md").read_text(), extensions=["tables", "sane_lists"])
    title = re.search(r"<h1>(.*?)</h1>", html)[1]
    html = html.replace(f"<h1>{title}</h1>", f'<div class="top"><h1>{title}</h1><img src="assets/logos/app-icon.svg" alt=""></div>', 1)
    html = re.sub(r"«[^»]*»", lambda m: f'<bdi dir="rtl" lang="fa">{m[0]}</bdi>', html)
    html = re.sub(r"<code>(#[0-9a-f]{6})</code>", r'<i class="sw" style="background:\1"></i><code>\1</code>', html)
    page = HERE / f".{name}.tmp.html"
    page.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><link rel="stylesheet" href="styles/tokens.css"><style>{CSS}</style>{html}</html>')
    try:
        chrome("--no-pdf-header-footer", f"--print-to-pdf={HERE / name}.pdf", page.as_uri())
    finally:
        page.unlink()

SHEETS = {"setup": ["1-guess", "2-total", "3-rate", "4-agree"], "tabs": ["5-this-week", "6-our-house", "7-chores"]}

def screens(name, width=390, height=844, out=None):
    """One picture with several phone screens side by side."""
    files = SHEETS[name]
    page = HERE / "screens" / f".{name}-{width}.tmp.html"
    page.write_text('<body style="margin:0;padding:24px;display:flex;gap:24px;background:#cfe5e1">' + "".join(
        f'<iframe src="{f}.html" width="{width}" height="{height}" style="border:0;border-radius:28px;flex:none"></iframe>' for f in files))
    try:
        chrome("--force-device-scale-factor=1.5", f"--window-size={len(files) * (width + 24) + 24},{height + 48}",
               f"--screenshot={out or HERE / 'screens' / (name + '.png')}", page.as_uri())
    finally:
        page.unlink()

if __name__ == "__main__":
    chrome("--force-device-scale-factor=1.5", "--window-size=1336,1290", f"--screenshot={HERE / 'styles' / 'components.png'}", (HERE / "styles" / "components.html").as_uri())
    with ThreadPoolExecutor() as pool:
        list(pool.map(screens, SHEETS))
        list(pool.map(pdf, ["brand-book", "design-system"]))
