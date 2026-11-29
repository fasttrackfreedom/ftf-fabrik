import sys, re, subprocess, markdown, pathlib

src, out, brand, sub_label = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
text = pathlib.Path(src).read_text(encoding="utf-8")
m = re.match(r"---\ntitle: (.*)\nsubtitle: (.*)\n---\n", text)
title, subtitle = m.group(1), m.group(2)
body_md = text[m.end():]
body_md = body_md.replace("- [ ] ", "- &#9744; ")
html_body = markdown.markdown(body_md, extensions=["tables"])
# each h1 starts a new page
html_body = html_body.replace("<hr />\n", "")

css = """
@page { size: A4; margin: 22mm 20mm 22mm 20mm;
  @bottom-center { content: counter(page); font-size: 9pt; color: #888; } }
body { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 11pt; line-height: 1.55; color: #1b1b22; }
 @page :first { margin: 0; @bottom-center { content: none; } }
.cover { height: 293mm; box-sizing: border-box; display: flex; flex-direction: column; justify-content: center;
  background: linear-gradient(160deg,#0f1020 0%,#1d1a3a 60%,#3b2a7a 100%); color: #fff;
  margin: 0; padding: 0 24mm; page-break-after: always; }
.cover .brand { font-size: 11pt; letter-spacing: 3px; text-transform: uppercase; color: #b9a8ff; }
.cover h1 { page-break-before: avoid; font-size: 40pt; line-height: 1.1; margin: 14px 0 18px; border: 0; color: #fff; }
.cover p { font-size: 15pt; color: #ddd8ff; max-width: 150mm; }
.cover .foot { margin-top: 40px; font-size: 10pt; color: #a9a3cf; }
h1 { page-break-before: always; font-size: 22pt; color: #2b1f6b; border-bottom: 3px solid #6c4cff; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 14pt; color: #3b2a7a; margin-top: 22px; }
blockquote { background: #f3f0ff; border-left: 4px solid #6c4cff; margin: 10px 0; padding: 10px 14px; font-size: 10pt; color: #2a2550; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; margin: 10px 0; }
th { background: #2b1f6b; color: #fff; text-align: left; padding: 6px; }
td { border-bottom: 1px solid #ddd; padding: 6px; vertical-align: top; }
li { margin: 3px 0; }
strong { color: #1a1440; }
.cover + h1 { page-break-before: avoid; }
"""
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title><style>{css}</style></head><body>
<div class="cover"><div class="brand">{brand}</div><h1>{title}</h1><p>{subtitle}</p><div class="foot">{sub_label}</div></div>
{html_body}</body></html>"""
htmlpath = pathlib.Path(out).with_suffix(".html")
htmlpath.write_text(html, encoding="utf-8")
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
  "--no-pdf-header-footer", f"--print-to-pdf={out}", str(htmlpath.resolve())], check=True,
  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("ok", out)
