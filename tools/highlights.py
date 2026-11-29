import subprocess
def shot(name, html, w, h):
    open(name+".html","w").write(html)
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--hide-scrollbars",f"--window-size={w},{h}",f"--screenshot={name}.png",name+".html"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
base="html,body{margin:0;background:#000;color:#ddd;font-family:'Helvetica Neue',Arial,sans-serif}"
def cover(label,fn):
    shot(fn,f"<html><head><style>{base}.c{{width:1080px;height:1920px;display:flex;align-items:center;justify-content:center}}.r{{width:620px;height:620px;border:3px solid #555;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:84px;letter-spacing:12px;color:#fff;font-weight:300}}</style></head><body><div class='c'><div class='r'>{label}</div></div></body></html>",1080,1920)
def story(lines,handle,fn):
    body="".join(f"<p>{l}</p>" for l in lines)
    shot(fn,f"<html><head><style>{base}.c{{width:1080px;height:1920px;display:flex;flex-direction:column;justify-content:center;padding:0 110px;box-sizing:border-box;position:relative}}p{{font-size:52px;line-height:1.5;letter-spacing:3px;text-transform:uppercase;font-weight:300;margin:0 0 50px}}b{{color:#fff;font-weight:700}}.h{{position:absolute;bottom:140px;left:0;right:0;text-align:center;color:#666;font-size:30px;letter-spacing:5px}}</style></head><body><div class='c'>{body}<div class='h'>@{handle}</div></div></body></html>",1080,1920)
sets={
 "de":("claudeweg",{"START":["Hier lernst du, wie <b>KI für dich arbeitet.</b>","Ich baue gerade öffentlich eine Seite, die von KI Agenten betrieben wird. Du siehst jeden Schritt."],
   "GRATIS":["<b>30 Tage Content in 1 Stunde</b>","Kostenloses Prompt Paket für einen Monat Reels, Karussells und Stories.","Den Link findest du <b>im Profil.</b>"],
   "BAUPLAN":["Ideen hat jeder. <b>Systeme haben wenige.</b>","Der <b>KI Autopilot Bauplan:</b> Nische, Angebot, Content System, 6 KI Agenten, 30 Tage Startplan, 15 Prompts.","Link <b>im Profil.</b> 27 €."],
   "FAQ":["<b>Brauche ich Programmierkenntnisse?</b> Nein.","<b>Kostet der Start etwas?</b> Alle Werkzeuge haben Gratis Stufen.","<b>Gibt es Einkommensgarantien?</b> Nein. Du bekommst ein System, keine Versprechen."]}),
 "en":("the.ai.freeway",{"START":["Learn how to make <b>AI work for you.</b>","I'm building a page run by AI agents in public. You see every step."],
   "FREE":["<b>30 Days of Content in 1 Hour</b>","Free prompt pack for a full month of Reels, carousels and Stories.","Get it via the <b>link in bio.</b>"],
   "BLUEPRINT":["Everyone has ideas. <b>Few have systems.</b>","The <b>AI Autopilot Blueprint:</b> niche, offer, content system, 6 AI agents, 30 day launch plan, 15 prompts.","<b>Link in bio.</b> $27."],
   "FAQ":["<b>Do I need to code?</b> No.","<b>Does it cost anything to start?</b> All tools have free tiers.","<b>Any income guarantee?</b> No. You get a system, not promises."]})}
for lang,(h,d) in sets.items():
    for k,lines in d.items():
        cover(k,f"{lang}_cover_{k}")
        story(lines,h,f"{lang}_story_{k}")
print("ok")
