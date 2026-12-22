"""Agent 02: Reel mit neuem Hook bauen.
Aufruf: python3 tools/agent02/reel.py test|full NAME de|en "HOOK" [HINTERGRUND DUNKEL]
test = 4 Prüfbilder unter /tmp/agent02/, full = fertiges Video unter site/m/agent02/NAME.mp4
Braucht: ffmpeg, pip install playwright, playwright install chromium"""
import sys,os,subprocess,threading,http.server
from playwright.sync_api import sync_playwright as P
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(H))
mode,name,lang,hook=sys.argv[1:5];bg,dk=(sys.argv[5:7] if len(sys.argv)>6 else ("#9ED8F5","#12264D"))
assert mode in("test","full") and lang in("de","en") and name.replace("_","").isalnum() and len(hook)<=48 and "<" not in hook
page,old,src=(("media.html","Dein Business hat keine Seite, die verkauft?","reel.mp4") if lang=="de" else ("media_en.html","Your business has no page that sells?","reel_en.mp4"))
s=open(f"{H}/{page}",encoding="utf-8").read();assert s.count(old)==1
s=s.replace(old,hook).replace("#FFC21A",bg).replace("#4A0D1B",dk).replace('show("s2",t>=2.15&&t<5.7)','show("s2",false)')
tmp=f"{H}/v_{name}.html";open(tmp,"w",encoding="utf-8").write(s)
os.makedirs("/tmp/agent02",exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=H,**k)
    def log_message(s,*a): pass
sv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Q);threading.Thread(target=sv.serve_forever,daemon=True).start()
m=lambda u:u if u<2.3 else u+3.2
try:
    with P() as p:
        b=p.chromium.launch();g=b.new_page(viewport={"width":1080,"height":1920});err=[];g.on("pageerror",lambda e:err.append(str(e)))
        g.goto(f"http://127.0.0.1:{sv.server_port}/v_{name}.html");g.wait_for_timeout(700);g.evaluate("document.fonts.ready.then(()=>1)")
        if mode=="test":
            for i,u in enumerate([.5,4.5,6.8,11.8]):
                g.evaluate(f"seek({m(u)})");g.screenshot(path=f"/tmp/agent02/{name}_{i}.jpg",type="jpeg",quality=80)
        else:
            v=f"/tmp/agent02/{name}.mp4"
            f=subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p {v}".split(),stdin=subprocess.PIPE)
            for i in range(384):
                g.evaluate(f"seek({m(i/30)})");f.stdin.write(g.screenshot(type="jpeg",quality=92))
            f.stdin.close();assert f.wait()==0
            subprocess.run(["ffmpeg","-v","error","-y","-i",v,"-i",f"{ROOT}/site/m/agent02/{src}","-map","0:v","-map","1:a","-c:v","copy","-af","atrim=0:12.8,afade=t=out:st=11.8:d=1","-c:a","aac","-b:a","160k","-t","12.8","-movflags","+faststart",f"{ROOT}/site/m/agent02/{name}.mp4"],check=True)
        b.close();assert not err,err
finally: os.remove(tmp)
print("ok",name)
