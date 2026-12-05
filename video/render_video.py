#!/usr/bin/env python3
"""Render the TickerBrief demo video frame by frame with PIL, pipe to ffmpeg.

Scenes (durations set from measured TTS segment lengths, 30 fps):
  A title      181 frames (0.8s pre-roll + seg_a 5.229s)
  B watchdog   417 frames (seg_b 13.907s)
  C terminal   411 frames (seg_c 13.693s)
  D NVDA card  440 frames (seg_d 14.657s)
  E TSLA card  430 frames (seg_e 14.336s)
  F freeze+close 733 frames (seg_f 23.729s + 0.7s tail)
Total 2612 frames = 87.07 s at 30 fps.
All numbers are from the live run 2026-12-05 13:43:46/13:43:51 WIB.
"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size): return ImageFont.truetype(FD + name, size)
F_TITLE = lambda s: F("DejaVuSans-Bold.ttf", s)
F_BODY  = lambda s: F("DejaVuSans.ttf", s)
F_BOLD  = lambda s: F("DejaVuSans-Bold.ttf", s)
F_MONO  = lambda s: F("DejaVuSansMono.ttf", s)
F_MONOB = lambda s: F("DejaVuSansMono-Bold.ttf", s)

BG=(11,18,32); PANEL=(17,28,48); PANEL2=(23,38,66); BLUE=(46,107,255)
LBLUE=(96,165,250); GREEN=(34,197,94); AMBER=(245,158,11); RED=(239,68,68)
TEXT=(235,240,248); MUTED=(148,163,184); DIM=(100,116,139)
TERM=(13,17,23); TERM_HDR=(22,27,34)

def ease_out(p): return 1-(1-max(0,min(1,p)))**3
def ease_in_out(p):
    p=max(0,min(1,p)); return p*p*(3-2*p)
def clamp01(p): return max(0.0,min(1.0,p))
def fade_in(t, start, dur): return ease_out(clamp01((t-start)/dur))
def slide_y(t, start, dur, dist=40): return int(dist*(1-ease_out(clamp01((t-start)/dur))))

def base_frame():
    return Image.new("RGB",(W,H),BG)

def txt_layer(img):
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); return ov, ImageDraw.Draw(ov)
def paste(img, ov): img.paste(Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB"),(0,0))
def text(d, xy, s, font, fill, anchor="la"):
    d.text(xy,s,font=font,fill=fill+(255,) if len(fill)==3 else fill,anchor=anchor)
def text_a(d, xy, s, font, fill, alpha, anchor="la"):
    d.text(xy,s,font=font,fill=fill+(int(255*clamp01(alpha)),),anchor=anchor)
def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def kicker(d, s, t, start=0.1, color=LBLUE):
    a=fade_in(t,start,0.5)
    text_a(d,(64,34),s,F_BOLD(22),color,a)
def footer_ts(d, t, start=0.2):
    a=fade_in(t,start,0.6)
    text_a(d,(64,H-44),"Data checked Dec 5, 2026, 13:43 WIB  /  06:43 UTC",F_MONO(19),MUTED,a)

# ---------------------------------------------------------------- scene A
def scene_a(i, n):
    t=i/FPS; img=base_frame(); d=ImageDraw.Draw(img)
    # animated diagonal bands
    for k in range(5):
        off=int(((t*24)+k*340)%(W+400))-200
        d.polygon([(off,720),(off+180,720),(off+420,0),(off+240,0)],fill=(13,24,46) if k%2 else (11,20,38))
    d.rectangle([0,0,W,8],fill=BLUE)
    a=fade_in(t,0.8,0.7); dy=slide_y(t,0.8,0.7,50)
    ov,od=txt_layer(img)
    od.text((64,150+dy),"TICKERBRIEF",font=F_TITLE(118),fill=TEXT+(int(255*a),))
    paste(img,ov)
    d2=ImageDraw.Draw(img)
    a2=fade_in(t,1.8,0.8)
    text_a(d2,(66,300),"An AI research analyst for",F_BODY(40),TEXT,a2)
    text_a(d2,(66,352),"tokenized stocks on Base.",F_BODY(40),LBLUE,a2)
    a3=fade_in(t,2.8,0.8)
    rrect(d2,(64,440,640,492),26,fill=PANEL2)
    text_a(d2,(88,453),"AGENTIC STOCK FINANCE  •  BASE",F_BOLD(22),TEXT,a3)
    # scrolling ticker tape
    tape="NVDAc  NAV $134.07948788   •   DEX $134.24   •   GAP +0.12%        TSLAc  NAV $405.884   •   DEX $408.96   •   GAP +0.76%        "
    fw=F_MONO(26); tw=d2.textlength(tape,font=fw)
    x=int(-((t*90)%tw))
    d2.rectangle([0,640,W,720],fill=(8,13,26))
    d2.rectangle([0,640,W,642],fill=BLUE)
    while x < W:
        d2.text((x,662),tape,font=fw,fill=(180,200,230)); x+=int(tw)
    return img

# ---------------------------------------------------------------- scene B
def scene_b(i, n):
    t=i/FPS; img=base_frame(); d=ImageDraw.Draw(img)
    kicker(d,"NOT A WATCHDOG",t)
    a=fade_in(t,0.3,0.6)
    text_a(d,(64,72),"TickerBrief does not watch.",F_TITLE(52),TEXT,a)
    text_a(d,(64,132),"It answers.",F_TITLE(52),LBLUE,a)
    # left card: watchdog
    lx,ly,lw,lh=64,220,560,330
    aL=fade_in(t,1.2,0.6); dx=int(60*(1-ease_out(clamp01((t-1.2)/0.6))))
    ov,od=txt_layer(img)
    od.rounded_rectangle([lx+dx,ly,lx+dx+lw,ly+lh],radius=20,fill=PANEL+(int(255*aL),),outline=RED+(int(255*aL),),width=2)
    paste(img,ov)
    d2=ImageDraw.Draw(img)
    text_a(d2,(lx+dx+32,ly+24),"A WATCHDOG",F_BOLD(26),RED,fade_in(t,1.6,0.5))
    items=[("Monitors prices around the clock",2.2),("Sends alerts and signals",2.9),("Raises a flag when prices move",3.6)]
    for s,st in items:
        a2=fade_in(t,st,0.4)
        text_a(d2,(lx+dx+32,ly+86+items.index((s,st))*62),"\u2717  "+s,F_BODY(25),TEXT,a2)
    text_a(d2,(lx+dx+32,ly+272),"That is StockSentinel, not us.",F_BODY(22),MUTED,fade_in(t,4.4,0.5))
    # right card: analyst
    rx,ry,rw,rh=656,220,560,330
    aR=fade_in(t,1.6,0.6); dx2=int(60*(1-ease_out(clamp01((t-1.6)/0.6))))
    ov,od=txt_layer(img)
    od.rounded_rectangle([rx-dx2,ry,rx-dx2+rw,ry+rh],radius=20,fill=PANEL+(int(255*aR),),outline=GREEN+(int(255*aR),),width=2)
    paste(img,ov)
    d2=ImageDraw.Draw(img)
    text_a(d2,(rx-dx2+32,ry+24),"TICKERBRIEF  -  ANALYST",F_BOLD(26),GREEN,fade_in(t,2.0,0.5))
    items2=[("On-demand brief, when you ask",2.6),("Verdict, key facts, risks",3.3),("What to watch next",4.0)]
    for s,st in items2:
        a2=fade_in(t,st,0.4)
        text_a(d2,(rx-dx2+32,ry+86+items2.index((s,st))*62),"\u2713  "+s,F_BODY(25),TEXT,a2)
    text_a(d2,(rx-dx2+32,ry+272),"The output is the report itself.",F_BODY(22),MUTED,fade_in(t,4.8,0.5))
    a3=fade_in(t,5.6,0.6)
    text_a(d2,(64,600),"No monitoring loop.  No alerts.  No trades.",F_BOLD(28),AMBER,a3)
    footer_ts(d2,t,6.0)
    return img

# ---------------------------------------------------------------- scene C
TERM_LINES=[
 ("# TickerBrief: NVDAc", TEXT),
 ("Data checked at: 2026-12-05 13:43:46 WIB / 06:43:46 UTC", MUTED),
 ("Verdict: Neutral", AMBER),
 ("NAV: $134.07948788  (updated 2026-12-04 23:01:48 UTC, stale)", TEXT),
 ("Chainlink NAV feed on Base: $134.07948788  (+0.0000%)", TEXT),
 ("Aerodrome DEX price: $134.24  (NVDAc/USDC)", GREEN),
 ("Gap (DEX vs frozen Friday NAV): +0.12%", GREEN),
 ("Saved: reports/2026-12-05-134346-NVDA.md", MUTED),
]
CMD="$ python3 agent/tickerbrief.py report NVDA"
def scene_c(i, n):
    t=i/FPS; img=base_frame(); d=ImageDraw.Draw(img)
    kicker(d,"LIVE RUN  •  REAL TERMINAL OUTPUT",t)
    a=fade_in(t,0.3,0.6)
    text_a(d,(64,72),"One command. Live data.",F_TITLE(48),TEXT,a)
    # terminal window
    tx,ty,tw,th=64,150,1152,480
    ov,od=txt_layer(img)
    od.rounded_rectangle([tx,ty,tx+tw,ty+th],radius=16,fill=TERM+(255,))
    paste(img,ov)
    d2=ImageDraw.Draw(img)
    d2.rounded_rectangle([tx,ty,tx+tw,ty+44],radius=16,fill=TERM_HDR)
    d2.rectangle([tx,ty+28,tx+tw,ty+44],fill=TERM_HDR)
    for k,c in enumerate([(239,68,68),(245,158,11),(34,197,94)]):
        d2.ellipse([tx+22+k*28,ty+15,tx+36+k*28,ty+29],fill=c)
    d2.text((tx+120,ty+10),"tickerbrief - bash",font=F_MONO(20),fill=MUTED)
    # typed command
    type_dur=2.6; nch=int(clamp01((t-1.0)/type_dur)*len(CMD))
    d2.text((tx+28,ty+62),CMD[:nch],font=F_MONOB(26),fill=GREEN)
    if t<1.0+type_dur and int(t*2)%2==0:
        cx=tx+28+d2.textlength(CMD[:nch],font=F_MONOB(26))
        d2.rectangle([cx,ty+64,cx+14,ty+94],fill=GREEN)
    # output lines appear one by one
    y=ty+108
    for j,(s,col) in enumerate(TERM_LINES):
        st=1.0+type_dur+0.35+j*1.05
        a2=fade_in(t,st,0.35)
        if a2>0:
            text_a(d2,(tx+28,y),s,F_MONO(23),col,a2)
        y+=42
    # blinking cursor at end
    if t>1.0+type_dur+0.35+len(TERM_LINES)*1.05 and int(t*2)%2==0:
        d2.rectangle([tx+28,y-38,tx+42,y-8],fill=GREEN)
    footer_ts(d2,t,1.0)
    return img

# ---------------------------------------------------------------- report card (D/E)
def report_card(t, ticker, name, nav, nav_upd, dex, gap, liq, chg, watch, gap_max=1.0):
    img=base_frame(); d=ImageDraw.Draw(img)
    kicker(d,"ANALYST REPORT  •  LIVE RUN",t)
    a=fade_in(t,0.2,0.6)
    text_a(d,(64,72),f"{ticker}  -  {name}",F_TITLE(46),TEXT,a)
    # verdict badge
    ab=fade_in(t,0.9,0.5); by=int(30*(1-ease_out(clamp01((t-0.9)/0.5))))
    ov,od=txt_layer(img)
    od.rounded_rectangle([880,66+by,1216,130+by],radius=32,fill=AMBER+(int(255*ab),))
    paste(img,ov)
    d2=ImageDraw.Draw(img)
    text_a(d2,(1048,80+by),"VERDICT: NEUTRAL",F_BOLD(26),(11,18,32),ab,anchor="ma")
    # rows
    rows=[
        ("NAV (frozen Friday)", nav, f"updated {nav_upd} UTC", AMBER, "FROZEN"),
        ("DEX price (Aerodrome)", dex, "NVDAc/USDC" if ticker=="NVDAc" else "TSLAc/USDC", GREEN, "LIVE 24/7"),
    ]
    y=170
    for label,val,sub,col,tag in rows:
        ar=fade_in(t,1.6+(rows.index((label,val,sub,col,tag)))*0.9,0.6)
        ov,od=txt_layer(img)
        od.rounded_rectangle([64,y,1216,y+96],radius=16,fill=PANEL+(int(255*ar),))
        paste(img,ov)
        d2=ImageDraw.Draw(img)
        text_a(d2,(92,y+16),label,F_BODY(22),MUTED,ar)
        text_a(d2,(92,y+46),val,F_MONOB(34),TEXT,ar)
        text_a(d2,(760,y+22),sub,F_BODY(20),MUTED,ar)
        text_a(d2,(760,y+52),tag,F_BOLD(22),col,ar)
        y+=112
    # gap bar
    ag=fade_in(t,3.6,0.6)
    text_a(d2,(64,412),"GAP  -  DEX vs frozen Friday NAV",F_BOLD(24),TEXT,ag)
    bx0,bx1,byy=140,1140,470
    d2.rectangle([bx0,byy,bx1,byy+26],fill=PANEL2)
    # 0.5% band
    cx=(bx0+bx1)//2; band=int(0.5/gap_max*(bx1-bx0)/2)
    d2.rectangle([cx-band,byy,cx+band,byy+26],fill=(38,58,96))
    d2.line([cx,byy-8,cx,byy+34],fill=MUTED,width=2)
    text_a(d2,(cx,byy+40),"0%",F_MONO(18),MUTED,ag,anchor="ma")
    text_a(d2,(cx-band,byy+40),"-0.5%",F_MONO(18),MUTED,ag,anchor="ma")
    text_a(d2,(cx+band,byy+40),"+0.5%",F_MONO(18),MUTED,ag,anchor="ma")
    text_a(d2,(bx0,byy+40),f"-{gap_max:.0f}%",F_MONO(18),MUTED,ag,anchor="la")
    text_a(d2,(bx1,byy+40),f"+{gap_max:.0f}%",F_MONO(18),MUTED,ag,anchor="ra")
    # animated marker
    gp=ease_out(clamp01((t-4.2)/1.6))
    mx=int(cx+gap/gap_max*(bx1-bx0)/2*gp)
    if gp>0:
        d2.rectangle([min(cx,mx),byy,max(cx,mx),byy+26],fill=GREEN)
        d2.ellipse([mx-11,byy-4,mx+11,byy+30],fill=GREEN,outline=(255,255,255),width=2)
    text_a(d2,(mx,byy-44),f"+{gap:.2f}%",F_BOLD(30),GREEN,ag,anchor="ma")
    # bottom facts
    a4=fade_in(t,6.2,0.6)
    text_a(d2,(64,556),f"Liquidity {liq}   •   24h change {chg}",F_BODY(24),TEXT,a4)
    text_a(d2,(64,596),"What to watch: "+watch,F_BODY(24),LBLUE,a4)
    footer_ts(d2,t,6.6)
    return img

def scene_d(i,n):
    return report_card(i/FPS,"NVDAc","NVIDIA Corporation","$134.07948788",
        "2026-12-04 23:01:48", "$134.24", 0.12, "$2,355,546 (deep)", "-6.84%",
        "Monday NAV resumption: does the gap persist or close?")
def scene_e(i,n):
    return report_card(i/FPS,"TSLAc","Tesla Inc.","$405.884",
        "2026-12-04 23:10:36", "$408.96", 0.76, "$126,340", "-1.34%",
        "Monday NAV resumption: does the gap persist or close?")

# ---------------------------------------------------------------- scene F
def scene_f(i,n):
    t=i/FPS; img=base_frame(); d=ImageDraw.Draw(img)
    # part 1: freeze explainer (0 - 12.5s)
    p1=clamp01(t/12.5)
    a=fade_in(t,0.2,0.6)
    text_a(d,(64,72),"Why the gap is not a mispricing",F_TITLE(46),TEXT,a)
    # timeline
    ay=250
    d.line([120,ay,1160,ay],fill=PANEL2,width=6)
    # Fri node
    a1=fade_in(t,1.2,0.6)
    d.ellipse([100,ay-22,144,ay+22],fill=AMBER)
    text_a(d,(122,ay-70),"FRI DEC 4",F_BOLD(22),AMBER,a1,anchor="ma")
    text_a(d,(122,ay+34),"23:01 UTC",F_MONO(20),TEXT,a1,anchor="ma")
    text_a(d,(122,ay+62),"NAV freezes",F_BODY(22),MUTED,a1,anchor="ma")
    # Sat node
    a2=fade_in(t,2.6,0.6)
    d.ellipse([1136,ay-22,1180,ay+22],fill=GREEN)
    text_a(d,(1158,ay-70),"SAT DEC 5",F_BOLD(22),GREEN,a2,anchor="ma")
    text_a(d,(1158,ay+34),"13:43 WIB",F_MONO(20),TEXT,a2,anchor="ma")
    text_a(d,(1158,ay+62),"DEX still trading",F_BODY(22),MUTED,a2,anchor="ma")
    # moving dot along timeline (DEX keeps moving, NAV frozen)
    dotx=int(140+((t*160)%1000))
    d.ellipse([dotx-9,ay-9,dotx+9,ay+9],fill=GREEN,outline=(255,255,255),width=2)
    # frozen NAV bar vs moving DEX wave
    a3=fade_in(t,4.0,0.6)
    text_a(d,(64,380),"NAV  24/5  -  frozen on weekends",F_BOLD(26),AMBER,a3)
    d.rectangle([64,424,616,448],fill=AMBER)
    text_a(d,(64,462),"Flat. No update until markets reopen.",F_BODY(22),MUTED,a3)
    text_a(d,(664,380),"DEX  24/7  -  keeps trading",F_BOLD(26),GREEN,a3)
    pts=[]
    for k in range(60):
        x=664+k*9
        y=436+int(10*math.sin(k*0.45+t*3))
        pts.append((x,y))
    d.line(pts,fill=GREEN,width=4)
    text_a(d,(664,462),"Live order flow, all weekend.",F_BODY(22),MUTED,a3)
    # sources chips
    srcs=["Coinbase Tokenized Stocks API","Chainlink NAV feeds on Base","Aerodrome DEX via DexScreener"]
    x=64
    for j,s in enumerate(srcs):
        a4=fade_in(t,6.0+j*0.9,0.5)
        wdt=int(d.textlength(s,font=F_BOLD(20))+36)
        ov,od=txt_layer(img)
        od.rounded_rectangle([x,530,x+wdt,530+46],radius=23,fill=PANEL2+(int(255*a4),),outline=BLUE+(int(255*a4),),width=2)
        paste(img,ov)
        d2=ImageDraw.Draw(img)
        text_a(d2,(x+18,542),s,F_BOLD(20),TEXT,a4)
        x+=wdt+16
    a5=fade_in(t,9.2,0.6)
    text_a(d,(64,600),"So on a weekend, TickerBrief caps the verdict at Neutral.",F_BOLD(26),TEXT,a5)
    # part 2: closing overlay fades in over part 1 (from ~12.5s)
    p2=clamp01((t-12.5)/1.2)
    if p2>0:
        ov=Image.new("RGBA",(W,H),(11,18,32,int(255*ease_in_out(p2))))
        img.paste(Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB"),(0,0))
        d=ImageDraw.Draw(img)
        a6=clamp01((t-13.2)/0.8); dy=int(30*(1-ease_out(a6)))
        text_a(d,(640,190+dy),"TICKERBRIEF",F_TITLE(96),TEXT,a6,anchor="ma")
        a7=clamp01((t-14.2)/0.8)
        text_a(d,(640,310),"Base Stocks Maxxing Season",F_BOLD(36),LBLUE,a7,anchor="ma")
        text_a(d,(640,360),"Agentic Stock Finance",F_BOLD(36),TEXT,a7,anchor="ma")
        a8=clamp01((t-15.4)/0.8)
        text_a(d,(640,440),"Every figure from a live run.",F_BODY(26),TEXT,a8,anchor="ma")
        text_a(d,(640,478),"Data checked Dec 5, 2026, 13:43 WIB.",F_BODY(26),MUTED,a8,anchor="ma")
        a9=clamp01((t-16.6)/0.8)
        text_a(d,(640,600),"Research only, not investment advice.",F_BODY(22),MUTED,a9,anchor="ma")
    return img

SCENES=[("a",scene_a,181),("b",scene_b,417),("c",scene_c,411),
        ("d",scene_d,440),("e",scene_e,430),("f",scene_f,733)]

def main():
    out=sys.argv[1] if len(sys.argv)>1 else "video/silent.mp4"
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
         "-crf","20","-preset","medium","-movflags","+faststart",out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    total=0
    for name,fn,n in SCENES:
        for i in range(n):
            frame=fn(i,n)
            p.stdin.write(frame.tobytes())
            total+=1
        print(f"scene {name}: {n} frames done, total {total}",flush=True)
    p.stdin.close(); p.wait()
    print("encoded",out,"frames",total,"rc",p.returncode)

if __name__=="__main__":
    main()
