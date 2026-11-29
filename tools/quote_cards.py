import subprocess, html, sys
cards = [
 ("de","claudeweg","Während du scrollst, <b>arbeitet die KI von jemand anderem.</b>"),
 ("de","claudeweg","Du brauchst kein Team. Du brauchst <b>ein System, das nicht schläft.</b>"),
 ("de","claudeweg","Die meisten nutzen KI zum Chatten. <b>Wenige nutzen sie, um frei zu werden.</b>"),
 ("en","the.ai.freeway","While you scroll, <b>someone else's AI is working.</b>"),
 ("en","the.ai.freeway","You don't need a team. <b>You need a system that never sleeps.</b>"),
 ("en","the.ai.freeway","Most people use AI to chat. <b>Few use it to get free.</b>"),
]
tpl = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1080px;height:1350px;background:#000}
.c{width:1080px;height:1350px;display:flex;flex-direction:column;justify-content:center;padding:0 110px;box-sizing:border-box;position:relative}
p{font-family:'Helvetica Neue',Arial,sans-serif;color:#d9d9d9;font-size:42px;line-height:1.55;letter-spacing:3px;text-transform:uppercase;font-weight:300;margin:0}
b{color:#fff;font-weight:700}
.h{position:absolute;bottom:70px;left:0;right:0;text-align:center;font-family:Arial;color:#6b6b6b;font-size:24px;letter-spacing:4px}
</style></head><body><div class="c"><p>{Q}</p><div class="h">@{H}</div></div></body></html>"""
for i,(lang,h,q) in enumerate(cards,1):
    f=f"card_{lang}_{i}.html"; open(f,"w").write(tpl.replace("{Q}",q).replace("{H}",h))
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--hide-scrollbars","--window-size=1080,1350",f"--screenshot=card_{lang}_{i}.png",f],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
print("ok")
