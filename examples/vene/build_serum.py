# -*- coding: utf-8 -*-
import os, numpy as np, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC=r"C:\Users\USER\Desktop\VENE_상세페이지\소스이미지"
OUT=r"C:\Users\USER\Desktop\VENE_상세페이지\세럼_상세"
FDIR=r"C:\Users\USER\AppData\Roaming\Claude\local-agent-mode-sessions\skills-plugin\14ff433d-90ed-4974-90e1-9ea66cfe67a5\9f2a1ebc-74bd-4050-ae5e-3d49ba70c192\skills\canvas-design\canvas-fonts"
SYS=r"C:\Windows\Fonts"
os.makedirs(OUT,exist_ok=True)
W=860
CHAR=(46,40,44); GRAY=(150,135,138); SOFT=(96,84,86)
ROSE=(208,96,112); ROSE2=(232,150,140); GOLD=(190,130,86)
AMBER=(210,155,55); AMBER2=(240,195,100)  # glow/serum accent
HILITE=(255,212,224); GHILITE=(255,248,210)
WHT=(255,255,255); CARDLINE=(247,222,228)
LT=(255,250,249); LTP=(255,210,214); LTS=(255,232,233)
DARK=(38,30,34); DARKP=(236,168,182)
BG_TOP=(255,249,244); BG_BOT=(252,232,228)

def ital(s): return ImageFont.truetype(os.path.join(FDIR,"Italiana-Regular.ttf"),s)
def gl(s):
    f=ImageFont.truetype(_N,s)
    try: f.set_variation_by_name('Bold')
    except: pass
    return f
def work(s): return ImageFont.truetype(os.path.join(FDIR,"WorkSans-Bold.ttf"),s)
def workr(s): return ImageFont.truetype(os.path.join(FDIR,"WorkSans-Regular.ttf"),s)
_N=os.path.join(SYS,"NotoSerifKR-VF.ttf")
def noto(s,b=False):
    f=ImageFont.truetype(_N,s)
    if b:
        try: f.set_variation_by_name('SemiBold')
        except: pass
    return f
def imgf(n):
    if not n.endswith(".png"): n+=".png"
    return Image.open(os.path.join(SRC,n)).convert("RGB")
def fill(im,w,h,va=0.5):
    r=max(w/im.width,h/im.height); nw,nh=int(im.width*r+1),int(im.height*r+1)
    im=im.resize((nw,nh)); x=(nw-w)//2; y=int((nh-h)*va); return im.crop((x,y,x+w,y+h))
def ctext(d,cx,y,t,f,c):
    w=d.textlength(t,font=f); d.text((cx-w/2,y),t,font=f,fill=c); return w
def lt(d,x,y,t,f,c): d.text((x,y),t,font=f,fill=c); return d.textlength(t,font=f)
def spaced(d,cx,y,t,f,c,sp=0,left=None):
    ws=[d.textlength(ch,font=f) for ch in t]; tot=sum(ws)+sp*(len(t)-1); x=left if left is not None else cx-tot/2
    for ch,w in zip(t,ws): d.text((x,y),ch,font=f,fill=c); x+=w+sp
    return tot
def bggrad(H,top=BG_TOP,bot=BG_BOT):
    bg=np.zeros((H,W,3),np.uint8)
    for y in range(H):
        t=(y/H)**0.85
        for k in range(3): bg[y,:,k]=int(top[k]*(1-t)+bot[k]*t)
    return Image.fromarray(bg).convert("RGBA")
def spark(d,x,y,s,c): d.polygon([(x,y-s),(x+s*0.28,y-s*0.28),(x+s,y),(x+s*0.28,y+s*0.28),(x,y+s),(x-s*0.28,y+s*0.28),(x-s,y),(x-s*0.28,y-s*0.28)],fill=c)
def rimg(cv,name,x,y,w,h,va=0.5,rad=24):
    im=fill(imgf(name),w,h,va); m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w,h],rad,fill=255); cv.paste(im,(x,y),m)
def glowimg(cv,name,x,y,w,h,va=0.5,rad=24):
    g=Image.new("RGBA",cv.size,(0,0,0,0)); ImageDraw.Draw(g).rounded_rectangle([x-12,y-12,x+w+12,y+h+12],rad+6,fill=(255,220,140,110)); cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(26))); rimg(cv,name,x,y,w,h,va,rad)
def card(d,x,y,w,h,fc=WHT,line=CARDLINE): d.rounded_rectangle([x,y,x+w,y+h],20,fill=fc,outline=line,width=2)
_IDX=[0]
def save(cv,n):
    if len(n)>3 and n[0].isdigit() and n[1].isdigit() and n[2]=='_': n=n[3:]
    _IDX[0]+=1; cv.convert("RGB").save(os.path.join(OUT,f"{_IDX[0]:02d}_{n}"))
_LOGO=Image.open(os.path.join(SRC,"logo_t.png")).convert("RGBA"); _LOGOL=Image.open(os.path.join(SRC,"logo_lt.png")).convert("RGBA")
def logo(cv,cx,y,w,light=False):
    L=_LOGOL if light else _LOGO; h=int(L.height*w/L.width); cv.alpha_composite(L.resize((w,h)),(int(cx-w/2),y)); return h
def lhead(d,x,y,eng,line1,line2,sub,hi=None,sz=44,ec=ROSE):
    lt(d,x,y,eng,work(15),ec); yy=y+30
    if hi and hi in line1:
        pre=line1.split(hi)[0]; post=line1.split(hi)[1]; cxp=x
        if pre: cxp+=lt(d,x,yy+6,pre,noto(sz,b=True),CHAR)
        hw=d.textlength(hi,font=noto(sz,b=True)); d.rounded_rectangle([cxp-4,yy+6,cxp+hw+10,yy+sz+14],8,fill=GHILITE); lt(d,cxp+3,yy+6,hi,noto(sz,b=True),CHAR); cxp+=hw+10
        if post: lt(d,cxp+6,yy+6,post,noto(sz,b=True),CHAR)
    else:
        lt(d,x,yy+6,line1,noto(sz,b=True),CHAR)
    yy+=sz+18
    if line2: lt(d,x,yy,line2,noto(sz,b=True),CHAR); yy+=sz+14
    if sub:
        for s in sub: lt(d,x,yy,s,noto(18),SOFT); yy+=34
    return yy
def wmark(d,txt,y=150,c=(254,248,235)): d.text((30,y),txt,font=gl(118),fill=c)
def bigbadge(d,cx,cy,num,unit,label,r=86,dark=False):
    ring=AMBER if not dark else AMBER2
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=ring,width=3,fill=(WHT if not dark else (52,42,46)))
    nf=gl(48); nw=d.textlength(num,font=nf); d.text((cx-nw/2-6,cy-40),num,font=nf,fill=ROSE if not dark else (245,180,196)); d.text((cx+nw/2-2,cy-22),unit,font=noto(16,b=True),fill=ROSE2)
    ctext(d,cx,cy+18,label,noto(15,b=True),CHAR if not dark else LT)
def surveyrow(d,x,y,w,label,pct):
    lt(d,x,y,label,noto(18,b=True),CHAR); pn=f"{pct}%"; pf=gl(24); pw=d.textlength(pn,font=pf); lt(d,x+w-pw,y-4,pn,pf,ROSE)
    by=y+32; d.rounded_rectangle([x,by,x+w,by+16],8,fill=(247,229,233))
    fw=int(w*pct/100); d.rounded_rectangle([x,by,x+fw,by+16],8,fill=ROSE); d.ellipse([x+fw-8,by,x+fw+8,by+16],fill=ROSE2)
def reviewcard(d,x,y,w,h,name,skin,text):
    card(d,x,y,w,h)
    for i in range(5): spark(d,x+32+i*26,y+32,10,AMBER)
    lt(d,x+22,y+54,name,noto(17,b=True),CHAR); lt(d,x+22+d.textlength(name,font=noto(17,b=True))+12,y+58,skin,noto(13),GRAY)
    yy=y+92
    for ln in text: lt(d,x+22,yy,ln,noto(15),SOFT); yy+=30
def certbadge(d,cx,cy,r,eng,kor):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=ROSE,width=2,fill=(255,248,250))
    d.ellipse([cx-r+11,cy-r+11,cx+r-11,cy+r-11],outline=(244,202,212),width=1)
    spark(d,cx,cy-34,9,AMBER); d.line([(cx-26,cy-58),(cx-12,cy-58)],fill=AMBER2,width=1); d.line([(cx+12,cy-58),(cx+26,cy-58)],fill=AMBER2,width=1)
    ctext(d,cx,cy-12,eng,work(13),ROSE); ctext(d,cx,cy+14,kor,noto(16,b=True),CHAR)
    d.line([(cx-30,cy+44),(cx+30,cy+44)],fill=AMBER2,width=1)
def htop(cv,name,eng,kor,sub,va=0.16,H=1400,imgr=0.5,dcol=(72,42,50),korsz=46):
    IMGH=int(H*imgr); img=fill(imgf(name),W,IMGH,va); cv.alpha_composite(img.convert("RGBA"),(0,0))
    ov=np.zeros((IMGH,W,4),np.uint8); st=int(min(IMGH*0.64,IMGH-250))
    for y in range(st,IMGH):
        t=(y-st)/(IMGH-st); ov[y,:,:3]=dcol; ov[y,:,3]=int(min(246,(t**0.72)*355))
    cv.alpha_composite(Image.fromarray(ov),(0,0)); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,IMGH-194,eng,work(16),(255,224,228),sp=7); ctext(d,cx,IMGH-160,kor,noto(korsz,b=True),LT)
    if sub: ctext(d,cx,IMGH-90,sub,noto(19),LTS)
    return IMGH
def numcard(d,y,stats,h=210):
    card(d,60,y,W-120,h); bw=(W-120)//len(stats)
    for i,(n,lb,sub) in enumerate(stats):
        bx=60+i*bw+bw//2; nw=ctext(d,bx,y+30,n,gl(56),ROSE); d.text((bx+nw/2+5,y+44),"%",font=work(17),fill=ROSE2)
        d.line([(bx-48,y+118),(bx+48,y+118)],fill=ROSE2,width=1); ctext(d,bx,y+130,lb,noto(18,b=True),CHAR); ctext(d,bx,y+162,sub,noto(14),GRAY)
        if i<len(stats)-1: d.line([(60+(i+1)*bw,y+28),(60+(i+1)*bw,y+108)],fill=(238,216,221),width=1)
    return y+h
def benefitlist(d,y,head,items,fc=(255,248,250)):
    n=len(items); ch=70+n*64+10; card(d,60,y,W-120,ch,fc=fc)
    lt(d,96,y+24,head,noto(18,b=True),ROSE); yy=y+72
    for lead,sub in items:
        spark(d,108,yy+11,9,AMBER); lt(d,134,yy,lead,noto(17,b=True),CHAR); lt(d,134,yy+28,sub,noto(14),SOFT); yy+=64
    return y+ch
def fb(name,va,H=1180,light=True,dark=True,dcol=(70,40,48)):
    cv=fill(imgf(name),W,H,va).convert("RGBA")
    if light:
        ov=np.zeros((H,W,4),np.uint8)
        for y in range(int(H*0.28)):
            t=1-y/(H*0.28); ov[y,:,:3]=(255,250,248); ov[y,:,3]=int((t**1.1)*195)
        cv.alpha_composite(Image.fromarray(ov))
    if dark:
        ov=np.zeros((H,W,4),np.uint8); st=int(H*0.55)
        for y in range(st,H):
            t=(y-st)/(H-st); ov[y,:,:3]=dcol; ov[y,:,3]=int(min(242,(t**0.9)*335))
        cv.alpha_composite(Image.fromarray(ov))
    return cv

# ── PAGE FUNCTIONS ──────────────────────────────────────────────

def p01():
    H=1120; imgH=int(H*0.65); cv=bggrad(H,bot=(252,238,226))
    photo=fill(imgf("muse"),W,imgH,va=0.18).convert("RGBA")
    fd=np.zeros((imgH,W,4),np.uint8); st=int(imgH*0.94)
    for y in range(st,imgH):
        t=(y-st)/(imgH-st); fd[y,:,:3]=(252,238,226); fd[y,:,3]=int((t**1.3)*255)
    photo.alpha_composite(Image.fromarray(fd)); cv.alpha_composite(photo,(0,0))
    d=ImageDraw.Draw(cv); cx=W//2; y0=imgH
    logo(cv,cx,y0+48,150)
    spaced(d,cx,y0+206,"GLOW SERUM",ital(50),CHAR,sp=6)
    spaced(d,cx,y0+268,"Tone Up   ·   Radiance Boost",work(15),ROSE,sp=2)
    spaced(d,cx,y0+314,"30ml / 1.01 fl.oz.",work(13),SOFT,sp=2)
    save(cv,"01_hero.png")

def p_story():
    H=1180; cv=fb("C6",0.5,H,light=False,dark=True,dcol=(66,44,50))
    ov=np.zeros((H,W,4),np.uint8)
    for y in range(H):
        t=y/H; ov[y,:,:3]=(66,44,50); ov[y,:,3]=int(52+(t**1.2)*150)
    cv.alpha_composite(Image.fromarray(ov))
    ts=np.zeros((H,W,4),np.uint8)
    for y in range(240):
        t=1-y/240; ts[y,:,:3]=(48,32,38); ts[y,:,3]=int((t**1.05)*182)
    cv.alpha_composite(Image.fromarray(ts)); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,70,"BRAND HERITAGE",work(15),(255,226,222),sp=7)
    ctext(d,cx,104,"베네치아의 빛에서",noto(30,b=True),LT)
    ctext(d,cx,146,"시작된 이야기",noto(30,b=True),LT)
    lines=["운하 위로 번지는 아침 햇살,","골목에 반짝이던 황금빛 빛 조각.","","봄날, 사랑하는 이의 얼굴을 비추던","그 빛을 담고 싶었습니다.","","\"오늘도, 빛나세요\"","그 마음을 피부에 담았습니다."]; yy=H-420
    for ln in lines:
        if ln=="": yy+=16; continue
        ctext(d,cx,yy,ln,noto(21),(255,243,241)); yy+=40
    save(cv,"02_story.png")

def p02():
    H=1180; cv=fb("C5b",0.25,H); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,60,"WHY GLOW SERUM",work(15),ROSE,sp=8)
    yb=H-296
    ctext(d,cx,yb,"매일 씻고 바르는데",noto(34),LTS)
    ctext(d,cx,yb+58,"왜 피부가 칙칙할까?",noto(52,b=True),LT)
    d.line([(cx-34,yb+152),(cx+34,yb+152)],fill=LTP,width=2)
    ctext(d,cx,yb+178,"멜라닌·각질·칙칙함의 악순환을 먼저 끊어야 합니다.",noto(20),LTS)
    save(cv,"03_hook.png")

def p03():
    H=1180; cv=fb("C5b",0.45,H,dcol=(64,44,46)); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,60,"THE REASON",work(15),ROSE,sp=8)
    yb=H-330
    ctext(d,cx,yb,"피부가 어두워지는 건",noto(34),LTS)
    ctext(d,cx,yb+56,"멜라닌만이 아닙니다",noto(50,b=True),LT)
    d.line([(cx-34,yb+142),(cx+34,yb+142)],fill=LTP,width=2)
    ctext(d,cx,yb+168,"각질 쌓임, 불균일한 피지, 산화 스트레스,",noto(20),LTS)
    ctext(d,cx,yb+206,"이 세 가지가 함께 피부를 칙칙하게 만듭니다.",noto(20),LTS)
    save(cv,"04_problem.png")

def p04():
    H=1240; cv=fb("S3",0.42,H,dcol=(72,40,48)); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,74,"THE SOLUTION",work(15),(190,155,80),sp=8)
    ctext(d,cx,110,"칙칙함의 근원에서부터",noto(34,b=True),(68,50,52))
    yb=H-476
    ctext(d,cx,yb,"답은,",noto(30),LTS)
    ctext(d,cx,yb+48,"루미 글로우 콤플렉스",noto(52,b=True),LT)
    spaced(d,cx,yb+130,"LUMI GLOW COMPLEX",work(15),LTP,sp=5)
    d.line([(cx-150,yb+172),(cx+150,yb+172)],fill=(214,190,120),width=1)
    items=[("나이아신아마이드","톤업·모공·항산화"),("비타민C 유도체","맑은 광채·멜라닌 억제"),("글로우 펩타이드","탄력 광채·생기")]
    ry=yb+200
    for kor,desc in items:
        spark(d,150,ry+12,8,(255,220,140)); d.text((180,ry),kor,font=noto(21,b=True),fill=LT); tw=d.textlength(desc,font=noto(17)); d.text((W-150-tw,ry+3),desc,font=noto(17),fill=LTS); ry+=64
    save(cv,"05_solution.png")

def p05():
    H=700; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2; wmark(d,"VENE",y=118,c=(254,248,230))
    y=lhead(d,60,72,"BRAND LAUNCH","런칭과 동시에","증명된 빛","",sz=42)
    lt(d,60,y+4,"출시와 함께 쏟아진 뜨거운 반응,",noto(18),SOFT)
    lt(d,60,y+38,"VENE가 약속한 광채를 지키고 있다는 증거입니다.",noto(18),SOFT)
    cy=y+106; ch=200; card(d,60,cy,W-120,ch)
    stats=[("5","일","세럼 사전예약 완판"),("97","%","재구매 의사"),("4.9","점","평균 만족도")]
    bw=(W-120)//3
    for i,(n,u,lb) in enumerate(stats):
        bx=60+i*bw+bw//2; nf=gl(58); nw=d.textlength(n,font=nf); d.text((bx-nw/2-8,cy+42),n,font=nf,fill=ROSE); d.text((bx+nw/2-2,cy+60),u,font=noto(18,b=True),fill=ROSE2)
        d.line([(bx-46,cy+128),(bx+46,cy+128)],fill=ROSE2,width=1); ctext(d,bx,cy+142,lb,noto(18,b=True),CHAR)
        if i<2: d.line([(60+(i+1)*bw,cy+42),(60+(i+1)*bw,cy+158)],fill=(238,216,221),width=1)
    by=cy+ch+22; card(d,60,by,W-120,92)
    ctext(d,cx,by+22,"먼저 만난 분들이 다시 찾는 세럼",noto(20,b=True),CHAR)
    ctext(d,cx,by+56,"VENE 글로우 세럼",noto(15),SOFT)
    save(cv,"14_social.png")

def p_niacinamide():
    H=1240; bg=np.zeros((H,W,3),np.uint8); top=(255,249,243); bot=(252,232,218)
    for y in range(H):
        t=(y/H)**0.9
        for k in range(3): bg[y,:,k]=int(top[k]*(1-t)+bot[k]*t)
    cv=Image.fromarray(bg).convert("RGBA"); d=ImageDraw.Draw(cv); cx=W//2
    wmark(d,"NIACINAMIDE",y=150,c=(254,244,226))
    lhead(d,60,72,"NIACINAMIDE","피부를 맑게 바꾸는","핵심 성분",["피부 전문가가 가장 주목하는 미백 성분,","나이아신아마이드 5%를 최적 농도로 담았습니다."],hi="맑게",sz=44)
    ccx,ccy,R=cx,560,200; pts=[]
    for i in range(6):
        a=math.radians(-90+i*60); pts.append((ccx+R*math.cos(a),ccy+R*math.sin(a)))
    for i in range(6):
        x1,y1=pts[i]; x2,y2=pts[(i+1)%6]; steps=24
        for s in range(0,steps,2):
            xa=x1+(x2-x1)*s/steps; ya=y1+(y2-y1)*s/steps; xb=x1+(x2-x1)*(s+1)/steps; yb=y1+(y2-y1)*(s+1)/steps
            d.line([(xa,ya),(xb,yb)],fill=AMBER2,width=2)
    rr=128; rimg(cv,"C5a",int(ccx-rr),int(ccy-rr),rr*2,rr*2,va=0.46,rad=rr)
    d=ImageDraw.Draw(cv); d.ellipse([ccx-rr-3,ccy-rr-3,ccx+rr+3,ccy+rr+3],outline=AMBER,width=3)
    labs=["톤업","모공 케어","피지 조절","항산화","멜라닌 억제","속광 부스팅"]
    for (px,py),lab in zip(pts,labs):
        d.line([(ccx,ccy),(px,py)],fill=(238,218,190),width=1)
        tw=d.textlength(lab,font=noto(16,b=True)); d.rounded_rectangle([px-tw/2-14,py-20,px-tw/2+tw+14,py+20],20,fill=AMBER); d.text((px-tw/2,py-12),lab,font=noto(16,b=True),fill=WHT)
    cy0=824; card(d,60,cy0,W-120,120)
    nw=ctext(d,250,cy0+18,"5",gl(50),ROSE); d.text((250+nw/2+4,cy0+32),"%",font=work(16),fill=ROSE2)
    ctext(d,250,cy0+88,"함유 농도",noto(15,b=True),CHAR)
    d.line([(440,cy0+20),(440,cy0+108)],fill=(238,216,221),width=1)
    ctext(d,610,cy0+26,"피부과 추천 최적 농도",noto(19,b=True),CHAR)
    ctext(d,610,cy0+72,"트러블 없이 맑게 케어",noto(14),SOFT)
    benefitlist(d,cy0+144,"나이아신아마이드가 채워지면, 이렇게 달라집니다",[
        ("칙칙하던 톤이 한 톤 밝아지게","멜라닌 생성을 억제해 얼굴 전체가 맑아집니다"),
        ("모공이 눈에 띄게 조여들게","피지 분비를 조절해 모공이 작아 보입니다"),
        ("화장 안 해도 속광이 나게","각질층을 정돈해 자연스러운 광채가 생깁니다")])
    save(cv,"06_niacinamide.png")

def p_vitc():
    H=1148; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2
    wmark(d,"VITAMIN C",y=140,c=(254,248,224))
    y=lhead(d,60,70,"VITAMIN C DERIVATIVE","광채는 ","항산화에서 시작","",hi="광채는 ",sz=42)
    lt(d,60,y+4,"산화 스트레스가 피부를 칙칙하고 거칠게 만듭니다.",noto(18),SOFT)
    lt(d,60,y+38,"비타민C 유도체가 산화를 막고 맑은 광채를 되살립니다.",noto(18),SOFT)
    py=y+92; pw=(W-120-20)//2; ph=300
    card(d,60,py,pw,ph,fc=(252,248,240))
    # before: dull/oxidized skin visualization
    d.rounded_rectangle([60+22,py+20,60+22+96,py+50],8,fill=(178,168,160)); d.text((60+38,py+27),"BEFORE",font=work(13),fill=WHT)
    # draw dull radial
    for angle in range(0,360,40):
        ax=60+pw//2+int(70*math.cos(math.radians(angle))); ay=py+ph//2+int(70*math.sin(math.radians(angle)))
        d.line([(60+pw//2,py+ph//2),(ax,ay)],fill=(200,185,170),width=2)
    d.ellipse([60+pw//2-45,py+ph//2-45,60+pw//2+45,py+ph//2+45],fill=(215,200,185),outline=(190,175,160),width=2)
    ctext(d,60+pw//2,py+ph-36,"산화된 피부 — 칙칙한 톤",noto(16,b=True),SOFT)
    ox2=60+pw+20; card(d,ox2,py,pw,ph,fc=(255,250,238))
    d.rounded_rectangle([ox2+22,py+20,ox2+22+82,py+50],8,fill=AMBER); d.text((ox2+38,py+27),"AFTER",font=work(13),fill=WHT)
    for angle in range(0,360,30):
        ax=ox2+pw//2+int(80*math.cos(math.radians(angle))); ay=py+ph//2+int(80*math.sin(math.radians(angle)))
        d.line([(ox2+pw//2,py+ph//2),(ax,ay)],fill=AMBER2,width=3)
    for angle in range(0,360,60):
        ax=ox2+pw//2+int(50*math.cos(math.radians(angle))); ay=py+ph//2+int(50*math.sin(math.radians(angle)))
        spark(d,ax,ay,8,AMBER)
    d.ellipse([ox2+pw//2-45,py+ph//2-45,ox2+pw//2+45,py+ph//2+45],fill=(255,240,200),outline=AMBER,width=2)
    ctext(d,ox2+pw//2,py+ph-36,"항산화로 채운 맑은 광채",noto(16,b=True),AMBER)
    ny=numcard(d,py+ph+24,[("91","톤 개선","4주 후"),("87","광채 증가","4주 후"),("83","항산화 효과","4주 후")])
    benefitlist(d,ny+22,"항산화로 채우면, 이렇게 달라집니다",[
        ("화사한 피부톤으로 균일하게","멜라닌 산화를 억제해 얼굴이 맑아집니다"),
        ("거칠던 결이 매끄럽게 정돈","산화 각질을 줄여 결이 부드러워집니다"),
        ("화장 없이도 생기가 도는 얼굴","속부터 차오른 광채가 자연스럽게 빛납니다")])
    save(cv,"07_vitc.png")

def p_glow():
    H=958; cv=bggrad(H,bot=(249,224,212))
    IMGH=htop(cv,"S4","LUMI GLOW COMPLEX","루미 글로우 콤플렉스","세 가지 광채 성분의 완벽한 균형",va=0.45,H=H,imgr=0.42,korsz=40)
    d=ImageDraw.Draw(cv); cx=W//2
    lt(d,60,IMGH+22,"한 병 안에 세 가지 광채 성분이",noto(18),SOFT)
    lt(d,60,IMGH+54,"톤·결·탄력 광채를 동시에 채웁니다.",noto(18),SOFT)
    glows=[("나이아신아마이드","톤업","멜라닌 억제로 톤을 균일하고 맑게 정돈","5.0"),
           ("비타민C 유도체","광채","항산화로 칙칙함을 덜고 빛나는 피부로","0.5"),
           ("글로우 펩타이드","탄력 광채","탄력을 더해 윤이 흐르는 피부로 마무리","0.3")]
    yy=IMGH+108
    for kor,tag,desc,pc in glows:
        card(d,60,yy,W-120,120)
        d.ellipse([86,yy+40,126,yy+80],outline=AMBER,width=2); spark(d,106,yy+60,9,AMBER)
        kw=d.textlength(kor,font=noto(21,b=True)); lt(d,150,yy+28,kor,noto(21,b=True),CHAR)
        tw=d.textlength(tag,font=noto(13,b=True)); d.rounded_rectangle([150+kw+12,yy+30,150+kw+12+tw+20,yy+56],13,fill=GHILITE); lt(d,150+kw+22,yy+33,tag,noto(13,b=True),CHAR)
        lt(d,150,yy+66,desc,noto(15),SOFT)
        pct=pc+"%"; pf=gl(26); pw=d.textlength(pct,font=pf); lt(d,W-86-pw,yy+54,pct,pf,AMBER)
        lbl="배합 함량"; lt(d,W-86-d.textlength(lbl,font=noto(11)),yy+22,lbl,noto(11),GRAY)
        yy+=138
    save(cv,"08_glow.png")

def p_ha():
    H=1240; bg=np.zeros((H,W,3),np.uint8); top=(255,249,247); bot=(250,228,232)
    for y in range(H):
        t=(y/H)**0.9
        for k in range(3): bg[y,:,k]=int(top[k]*(1-t)+bot[k]*t)
    cv=Image.fromarray(bg).convert("RGBA"); d=ImageDraw.Draw(cv); cx=W//2
    wmark(d,"HYALURONIC",y=150,c=(254,240,240))
    lhead(d,60,72,"HYALURONIC ACID","세럼에도","깊은 수분층을",["분자 크기가 다른 3가지 히알루론산이","세럼과 함께 속 깊이 수분을 채웁니다."],hi="깊은",sz=44)
    ccx,ccy,R=cx,560,200; pts=[]
    for i in range(6):
        a=math.radians(-90+i*60); pts.append((ccx+R*math.cos(a),ccy+R*math.sin(a)))
    for i in range(6):
        x1,y1=pts[i]; x2,y2=pts[(i+1)%6]; steps=24
        for s in range(0,steps,2):
            xa=x1+(x2-x1)*s/steps; ya=y1+(y2-y1)*s/steps; xb=x1+(x2-x1)*(s+1)/steps; yb=y1+(y2-y1)*(s+1)/steps
            d.line([(xa,ya),(xb,yb)],fill=ROSE2,width=2)
    rr=128; rimg(cv,"C4",int(ccx-rr),int(ccy-rr),rr*2,rr*2,va=0.5,rad=rr)
    d=ImageDraw.Draw(cv); d.ellipse([ccx-rr-3,ccy-rr-3,ccx+rr+3,ccy+rr+3],outline=ROSE,width=3)
    labs=["속수분 충전","24H 지속","광채 수분","탱탱한 볼륨","장벽 강화","매끄러운 결"]
    for (px,py),lab in zip(pts,labs):
        d.line([(ccx,ccy),(px,py)],fill=(238,210,218),width=1)
        tw=d.textlength(lab,font=noto(16,b=True)); d.rounded_rectangle([px-tw/2-14,py-20,px-tw/2+tw+14,py+20],20,fill=ROSE); d.text((px-tw/2,py-12),lab,font=noto(16,b=True),fill=WHT)
    cy0=824; card(d,60,cy0,W-120,120)
    nw=ctext(d,250,cy0+18,"24",gl(50),ROSE); d.text((250+nw/2+4,cy0+32),"H",font=work(16),fill=ROSE2)
    ctext(d,250,cy0+88,"수분 지속력",noto(15,b=True),CHAR)
    d.line([(440,cy0+20),(440,cy0+108)],fill=(238,216,221),width=1)
    ctext(d,610,cy0+26,"3중 분자량 설계",noto(19,b=True),CHAR)
    ctext(d,610,cy0+72,"표면·각질·심층 동시 케어",noto(14),SOFT)
    benefitlist(d,cy0+144,"수분이 채워지면, 광채도 달라집니다",[
        ("아침까지 마르지 않는 속촉촉","자는 동안에도 수분이 유지돼 당김이 없습니다"),
        ("수분 광채가 자연스럽게 올라오게","속 가득 찬 수분이 피부를 빛나게 해줍니다"),
        ("잔주름이 도드라지지 않게","속부터 차오른 수분이 결을 부드럽게 펴줍니다")])
    save(cv,"09_ha.png")

def p_clinical():
    H=1300; cv=Image.new("RGBA",(W,H),DARK+(255,)); d=ImageDraw.Draw(cv); cx=W//2
    rimg(cv,"C5a",60,80,W-120,420,va=0.18); d=ImageDraw.Draw(cv)
    bigbadge(d,W-160,168,"3.2","배","광채 개선 효과",r=82,dark=True)
    lt(d,60,540,"CLINICAL TEST",work(16),DARKP)
    lt(d,60,576,"깊고 확실하게, 속부터",noto(40,b=True),LT)
    lt(d,60,632,"빛나는 효과",noto(40,b=True),LT)
    lt(d,60,700,"피부 전문기관 인체적용시험으로 검증한",noto(18),(210,196,200))
    lt(d,60,734,"톤업·광채·수분·결 4중 개선 효과.",noto(18),(210,196,200))
    stats=[("91","톤 개선"),("87","광채 증가"),("89","수분 개선"),("85","결 개선")]; bw=(W-120)//4
    for i,(n,lb) in enumerate(stats):
        bx=60+i*bw+bw//2; nw=ctext(d,bx,810,n,gl(54),(245,210,160)); d.text((bx+nw/2+4,824),"%",font=work(15),fill=DARKP)
        ctext(d,bx,890,lb,noto(16,b=True),LT)
        if i<3: d.line([(60+(i+1)*bw,818),(60+(i+1)*bw,886)],fill=(80,66,72),width=1)
    d.rounded_rectangle([60,968,W-60,1244],18,outline=(86,70,76),width=2,fill=(46,37,41))
    spaced(d,cx,996,"TEST CONDITION",work(13),DARKP,sp=4)
    ctext(d,cx,1024,"한국피부과학연구원 · 성인 여성 20명 · 4주",noto(17,b=True),LT)
    ctext(d,cx,1058,"2025.08.18 ~ 2025.09.11",noto(15),(190,176,180))
    chips=["톤업","속광","모공","잔주름"]; cw2=(W-180)//4
    for i,lab in enumerate(chips):
        cxx=90+i*cw2; d.rounded_rectangle([cxx,1112,cxx+cw2-16,1180],16,fill=(60,48,54),outline=(120,100,108),width=1)
        ccx2=cxx+30; d.ellipse([ccx2-11,1138,ccx2+11,1160],outline=(245,210,150),width=2)
        d.line([(ccx2-5,1149),(ccx2-1,1154)],fill=(245,210,150),width=2); d.line([(ccx2-1,1154),(ccx2+6,1143)],fill=(245,210,150),width=2)
        lt(d,cxx+50,1136,lab,noto(15,b=True),LT)
    save(cv,"10_clinical.png")

def p_survey():
    H=828; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2; wmark(d,"SURVEY",y=140,c=(254,248,230))
    y=lhead(d,60,72,"SATISFACTION SURVEY","100명이","직접 경험","",hi="100명이",sz=42)
    lt(d,60,y+4,"실사용자 100명에게 4주간 사용을 부탁했습니다.",noto(18),SOFT)
    lt(d,60,y+38,"대부분이 맑아진 피부를 체감했다고 답했습니다.",noto(18),SOFT)
    hy=y+88; card(d,60,hy,W-120,192,fc=(255,250,240))
    nw=lt(d,104,hy+30,"95",gl(76),ROSE); d.text((104+nw+8,hy+48),"%",font=gl(30),fill=ROSE2)
    lt(d,108,hy+146,"전반적 만족도",noto(17,b=True),CHAR)
    d.line([(372,hy+46),(372,hy+156)],fill=(240,218,224),width=1); sy=hy+58
    for slb,sv in [("재구매 의사","93%"),("자극 없음","98%")]:
        lt(d,408,sy+4,slb,noto(18,b=True),CHAR); vw=d.textlength(sv,font=gl(30)); lt(d,W-104-vw,sy-4,sv,gl(30),ROSE); sy+=64
    yy=hy+222
    for lb,pct in [("톤업 체감",91),("광채 개선 체감",87),("수분감 체감",93),("결 정돈 체감",88)]:
        surveyrow(d,80,yy,W-160,lb,pct); yy+=68
    save(cv,"12_survey.png")

def p_ba():
    H=1020; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2
    lt(d,60,72,"BEFORE & AFTER",work(15),ROSE)
    lt(d,60,102,"4주, 거울 앞에서",noto(42,b=True),CHAR)
    iw=372; ih=420; gap=18; x0=(W-iw*2-gap)//2; y=190
    glowimg(cv,"C5b",x0,y,iw,ih,va=0.2); glowimg(cv,"C5a",x0+iw+gap,y,iw,ih,va=0.2); d=ImageDraw.Draw(cv)
    d.rounded_rectangle([x0+14,y+14,x0+112,y+50],9,fill=(150,140,140)); d.text((x0+30,y+21),"BEFORE",font=work(14),fill=WHT)
    d.rounded_rectangle([x0+iw+gap+14,y+14,x0+iw+gap+100,y+50],9,fill=AMBER); d.text((x0+iw+gap+26,y+21),"AFTER",font=work(14),fill=WHT)
    yy=y+ih+28
    ctext(d,cx,yy,"칙칙하던 톤이 4주 만에 맑고 빛나게",noto(21,b=True),CHAR)
    ctext(d,cx,yy+38,"불균일한 피부가 균일하고 화사하게 정돈됩니다",noto(16),SOFT)
    gy=yy+86; gh=224; card(d,60,gy,W-120,gh)
    lt(d,92,gy+22,"주차별 톤업 추이",noto(18,b=True),CHAR)
    rt="단위 %"; lt(d,W-92-d.textlength(rt,font=noto(13)),gy+27,rt,noto(13),GRAY)
    data=[("1주",38),("2주",65),("4주",91)]; gx0=170; gx1=W-170; base=gy+gh-48; topY=gy+98
    px=[gx0+(gx1-gx0)*i/2 for i in range(3)]; py=[base-(base-topY)*(v/100) for _,v in data]
    d.line([(gx0,base),(gx1,base)],fill=(236,214,219),width=1)
    for i in range(2): d.line([(px[i],py[i]),(px[i+1],py[i+1])],fill=AMBER,width=4)
    for i,(lab,v) in enumerate(data):
        d.line([(px[i],py[i]+8),(px[i],base)],fill=(246,224,196),width=1)
        d.ellipse([px[i]-8,py[i]-8,px[i]+8,py[i]+8],fill=AMBER,outline=WHT,width=3)
        ctext(d,px[i],py[i]-48,f"+{v}",gl(30),AMBER)
        ctext(d,px[i],base+14,lab,noto(15,b=True),SOFT)
    save(cv,"11_beforeafter.png")

def p_review():
    H=1240; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2; wmark(d,"REVIEW",y=140,c=(254,248,230))
    y=lhead(d,60,72,"REAL REVIEW","먼저 빛난","분들의 이야기","",sz=42)
    sy=y+8; card(d,60,sy,W-120,104)
    nw=ctext(d,180,sy+20,"4.9",gl(48),ROSE); lt(d,180+nw/2+8,sy+52,"/ 5.0",noto(15),SOFT)
    for i in range(5): spark(d,372+i*34,sy+36,12,AMBER)
    lt(d,372,sy+62,"실사용자 1,156명 평균 만족도",noto(14),SOFT)
    revs=[
        ("김하은","건성·30대",["아침마다 칙칙해서 고민이었는데,","2주 만에 거울 보는 게 즐거워졌어요. 확실히 밝아졌어요."]),
        ("박지민","민감성·20대",["예민한 피부라 세럼은 무서웠는데","트러블 없이 잘 맞고, 바르면 즉시 촉촉해져요."]),
        ("이수연","복합성·30대",["나이아신아마이드 세럼 많이 써봤는데,","이건 자극 없이 빠르게 맑아지는 게 느껴졌어요."]),
        ("정민지","건성·40대",["크림이랑 같이 쓰니까 광채가 확실히 달라졌어요.","피부가 훨씬 균일해진 것 같아요."]),
        ("한소희","지성·20대",["끈적임 없이 산뜻하게 흡수되는데 보습도 돼요.","모공도 조금 작아진 것 같아서 재구매 예정이에요."])]
    yy=sy+126
    for name,skin,text in revs:
        reviewcard(d,60,yy,W-120,156,name,skin,text); yy+=172
    save(cv,"13_review.png")

def p_texture():
    H=1520; cv=bggrad(H); d=ImageDraw.Draw(cv)
    lt(d,60,66,"TEXTURE",work(15),ROSE)
    lt(d,60,96,"스미는 순간, 피부가 빛나다",noto(38,b=True),CHAR)
    lt(d,60,164,"가볍고 산뜻하게. 닿는 순간 부드럽게 퍼지며",noto(17),SOFT)
    lt(d,60,196,"끈적임 없이 흡수되어 광채로 마무리됩니다.",noto(17),SOFT)
    cuts=[("C4","물처럼 가볍고 산뜻한 제형",0.35),("C4","부드럽게 스며드는 흡수력",0.55),("C5a","맑은 광채로 마무리",0.32)]
    iw=W-120; ih=300; yy=248
    for nm,cap,va in cuts:
        glowimg(cv,nm,60,yy,iw,ih,va=va,rad=24); dd=ImageDraw.Draw(cv)
        tw=dd.textlength(cap,font=noto(19,b=True)); dd.rounded_rectangle([W//2-tw/2-22,yy+ih-54,W//2+tw/2+22,yy+ih-12],19,fill=WHT)
        ctext(dd,W//2,yy+ih-49,cap,noto(19,b=True),CHAR); yy+=ih+22
    benefitlist(d,yy,"이런 사용감이 좋습니다",[
        ("물처럼 가볍게 스며들어","두껍게 쌓이지 않고 피부 속으로 바로 흡수됩니다"),
        ("끈적임 없이 산뜻한 마무리","바른 직후 메이크업을 바로 올려도 됩니다"),
        ("매일 써도 가벼운 데일리 세럼","아침·저녁 모두 부담 없이 사용 가능합니다")])
    save(cv,"15_texture.png")

def p_cert():
    H=646; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2; wmark(d,"CERTIFIED",y=150,c=(254,248,224))
    y=lhead(d,60,72,"CERTIFIED SAFE","믿을 수 있는","순한 처방","",sz=42)
    lt(d,60,y+4,"피부가 예민한 날에도 안심하고 쓸 수 있도록,",noto(18),SOFT)
    lt(d,60,y+38,"까다로운 기준으로 검증했습니다.",noto(18),SOFT)
    certs=[("VEGAN","비건 인증"),("LOW","저자극 테스트"),("NON-COMEDO","논코메도제닉"),("DERMA","피부과 테스트")]
    r=82; gap=(W-120-r*2*4)//3; x0=60+r
    for i,(eng,kor) in enumerate(certs): certbadge(d,x0+i*(r*2+gap),y+170,r,eng,kor)
    card(d,60,y+300,W-120,90)
    ctext(d,cx,y+320,"향료·파라벤·색소·알코올·미네랄오일 무첨가",noto(19,b=True),CHAR)
    ctext(d,cx,y+352,"민감성 피부 대상 인체적용시험 완료 · 비건 원료 사용",workr(13),SOFT)
    save(cv,"17_cert.png")

def p_clean():
    H=792; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2
    y=lhead(d,60,72,"CLEAN FORMULA","피부에","필요한 것만","",hi="필요한 것만",sz=42)
    lt(d,60,y+4,"민감한 날에도 안심할 수 있도록, 피부에 부담이 될 수 있는",noto(18),SOFT)
    lt(d,60,y+38,"6가지 성분을 처음부터 덜어냈습니다.",noto(18),SOFT)
    frees=[("인공향료","향에 예민한 피부도 부담 없이"),("파라벤","논란 성분 없이 안심하고"),("알코올","자극·건조함 없이 순하게"),("미네랄오일","모공 막힘 걱정 없이"),("동물성 원료","비건 지향 깨끗한 처방"),("동물실험","동물실험 없는 윤리적 생산")]
    bw=370; bh=98; gap=16; x0=(W-bw*2-gap)//2; y0=y+88
    for i,(t,reason) in enumerate(frees):
        r=i//2; c=i%2; bx=x0+c*(bw+gap); by=y0+r*(bh+gap); card(d,bx,by,bw,bh)
        d.ellipse([bx+24,by+34,bx+54,by+64],outline=ROSE,width=2)
        d.line([(bx+32,by+49),(bx+38,by+57)],fill=ROSE,width=3); d.line([(bx+38,by+57),(bx+47,by+41)],fill=ROSE,width=3)
        lt(d,bx+72,by+22,t,noto(19,b=True),CHAR)
        tw=d.textlength("FREE",font=noto(13,b=True)); lt(d,bx+bw-22-tw,by+26,"FREE",noto(13,b=True),ROSE2)
        lt(d,bx+72,by+54,reason,noto(13),SOFT)
    by2=y0+3*(bh+gap)+10; card(d,60,by2,W-120,92,fc=(255,250,238))
    spark(d,98,by2+46,11,AMBER)
    lt(d,128,by2+20,"순한 처방, 그래서 매일 안심하고",noto(19,b=True),CHAR)
    lt(d,128,by2+52,"예민한 피부도 부담 없이 사용할 수 있습니다.",noto(16),SOFT)
    save(cv,"16_clean.png")

def p_howto():
    H=1340; cv=bggrad(H)
    IMGH=htop(cv,"C2","HOW TO USE","하루 두 번, 토너 다음에","아침·저녁 토너 직후 VENE 세럼을 바릅니다",va=0.10,H=H,imgr=0.60,korsz=42)
    d=ImageDraw.Draw(cv)
    lt(d,60,IMGH+22,"토너 다음, 크림 바르기 전 세럼을 먼저 사용합니다.",noto(18),SOFT)
    steps=[("01","적당량을 펌핑","손등에 1~2펌프 (약 1ml) 펌핑"),("02","안에서 바깥으로","얼굴 안쪽에서 바깥 방향으로 부드럽게"),("03","완전히 흡수시키기","손바닥으로 가볍게 눌러 흡수를 도움")]
    yy=IMGH+70
    for n,t,desc in steps:
        card(d,60,yy,W-120,94)
        d.ellipse([86,yy+23,150,yy+71],outline=AMBER,width=2); ctext(d,118,yy+29,n,gl(28),AMBER)
        lt(d,182,yy+24,t,noto(21,b=True),CHAR); lt(d,182,yy+58,desc,noto(15),SOFT); yy+=108
    card(d,60,yy+2,W-120,90,fc=(255,250,238)); spark(d,98,yy+47,11,AMBER)
    lt(d,128,yy+21,"TIP. 크림과 함께 쓰면 광채가 배가됩니다",noto(19,b=True),AMBER)
    lt(d,128,yy+53,"세럼 흡수 후 VENE 로즈 크림으로 마무리하면 더욱 효과적입니다.",noto(15),SOFT)
    save(cv,"18_howto.png")

def p_skintype():
    H=1620; cv=bggrad(H)
    IMGH=htop(cv,"C1","FOR YOUR SKIN","이런 분께 추천합니다","피부 고민에 맞게 선택하세요",va=0.10,H=H,imgr=0.60,korsz=42)
    d=ImageDraw.Draw(cv)
    lt(d,60,IMGH+22,"피부 고민에 맞춰, VENE 세럼이 이렇게 채워드립니다.",noto(18),SOFT)
    types=[("칙칙한 피부","맑은 톤이 고민인","나이아신아마이드 5%","멜라닌을 억제해 균일한 맑은 톤으로"),
           ("불균일한 톤","잡티·색소침착이 고민인","비타민C 유도체 + 나이아신아마이드","항산화로 색소 침착을 케어"),
           ("광채 없는 피부","생기가 없고 지쳐 보이는","글로우 펩타이드 + 히알루론산","탄력 광채로 생기 있는 피부로"),
           ("모공·피지","모공이 크고 피지가 많은","나이아신아마이드 + 저자극 처방","피지 조절로 모공을 조이고 결을 정돈")]
    yy=IMGH+66
    for t,who,ing,eff in types:
        card(d,60,yy,W-120,120)
        d.ellipse([86,yy+42,122,yy+78],outline=AMBER,width=2); spark(d,104,yy+60,8,AMBER)
        tw=d.textlength(t,font=noto(21,b=True)); lt(d,146,yy+22,t,noto(21,b=True),CHAR)
        lt(d,146+tw+12,yy+28,who,noto(14),GRAY)
        iw2=d.textlength(ing,font=noto(14,b=True)); d.rounded_rectangle([146,yy+56,146+iw2+24,yy+84],14,fill=GHILITE); lt(d,158,yy+60,ing,noto(14,b=True),CHAR)
        lt(d,146,yy+90,eff,noto(15),SOFT); yy+=134
    save(cv,"19_skintype.png")

def p_prod():
    H=1150; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,76,"THE PRODUCT",work(15),ROSE,sp=8)
    ctext(d,cx,108,"이게, 당신이 받는 제품입니다",noto(34,b=True),CHAR)
    ctext(d,cx,164,"VENE 글로우 세럼 · 30ml 정품",noto(16),SOFT)
    iw=540; ih=652; ix=(W-iw)//2; iy=214
    glowimg(cv,"serum",ix,iy,iw,ih,va=0.46,rad=28); d=ImageDraw.Draw(cv)
    chips=[("30ml","넉넉한 정량"),("ALL SKIN","모든 피부용"),("6-FREE","무첨가 처방")]
    cyy=iy+ih+46; cw=(W-120)//3
    for i,(t,s) in enumerate(chips):
        bx=60+i*cw+cw//2; ctext(d,bx,cyy,t,noto(24,b=True),ROSE); ctext(d,bx,cyy+38,s,noto(14),SOFT)
        if i<2: d.line([(60+(i+1)*cw,cyy+2),(60+(i+1)*cw,cyy+54)],fill=(238,216,221),width=1)
    logo(cv,cx,cyy+92,136)
    save(cv,"product.png")

def p_compare():
    H=1040; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2
    spaced(d,cx,72,"WHY VENE",work(15),ROSE,sp=8)
    ctext(d,cx,104,"무엇이 다를까요?",noto(36,b=True),CHAR)
    ctext(d,cx,160,"일반 미백 세럼과 VENE 글로우 세럼을 비교했습니다",noto(16),SOFT)
    rows=[("핵심 성분","루미 글로우 콤플렉스","단순 나이아신아마이드"),("농도","나이아신아마이드 5%","1~2% 수준"),("광채 케어","3중 광채 복합 성분","단일 성분 위주"),("수분 지속","3중 HA · 24시간","표면 보습 위주"),("무첨가","6가지 무첨가 처방","제품마다 상이"),("마무리감","산뜻한 광채 수분막","끈적이거나 무거움")]
    lx=60; lw=174; vx=lx+lw; vw=(W-120-lw)//2; gx=vx+vw; rowh=116; ty=214; th=56+len(rows)*rowh
    d.rounded_rectangle([vx-2,ty,vx+vw+2,ty+th],18,fill=(255,250,234),outline=AMBER2,width=2)
    ctext(d,vx+vw//2,ty+18,"VENE 글로우 세럼",noto(17,b=True),AMBER)
    ctext(d,gx+vw//2,ty+20,"일반 세럼",noto(15,b=True),GRAY)
    for i,(lb,v,g) in enumerate(rows):
        ry=ty+56+i*rowh; mid=ry+rowh//2
        if i>0: d.line([(lx,ry),(vx-8,ry)],fill=(238,220,224),width=1); d.line([(gx+10,ry),(W-60,ry)],fill=(238,220,224),width=1)
        lt(d,lx+4,mid-13,lb,noto(16,b=True),CHAR); ctext(d,vx+vw//2,mid-14,v,noto(15,b=True),CHAR); ctext(d,gx+vw//2,mid-13,g,noto(15),SOFT)
    save(cv,"compare.png")

def p_set():
    H=1000; cv=bggrad(H,bot=(250,228,234)); d=ImageDraw.Draw(cv); cx=W//2
    y=lhead(d,60,72,"PERFECT ROUTINE","함께 쓰면","완성되는 루틴","",sz=40)
    lt(d,60,y+4,"맑은 광채를 깨우는 세럼과 수분을 가두는 크림, 두 단계로 완성됩니다.",noto(18),SOFT)
    iw=372; ih=478; gap=16; x0=(W-iw*2-gap)//2; iy=y+58
    rimg(cv,"serum",x0,iy,iw,ih,va=0.5); rimg(cv,"cream",x0+iw+gap,iy,iw,ih,va=0.5); d=ImageDraw.Draw(cv)
    caps=[("STEP 01","VENE 글로우 세럼","맑은 광채를 깨우는 첫 단계"),("STEP 02","VENE 로즈 크림","수분을 가두는 마무리")]
    cyy=iy+ih+22
    for i,(s,nm,desc) in enumerate(caps):
        fx=x0+i*(iw+gap)+iw//2; spaced(d,fx,cyy,s,work(13),ROSE,sp=3); ctext(d,fx,cyy+24,nm,noto(20,b=True),CHAR); ctext(d,fx,cyy+58,desc,noto(14),SOFT)
    sy=cyy+92; card(d,60,sy,W-120,96,fc=(255,250,238)); spark(d,100,sy+48,11,AMBER)
    lt(d,130,sy+20,"함께 쓰면, 광채와 보습이 동시에",noto(19,b=True),CHAR)
    lt(d,130,sy+52,"세럼이 광채를 깨우고, 크림이 수분을 가둬 하루 종일 빛납니다.",noto(14),SOFT)
    save(cv,"20_set.png")

def p_spec():
    H=1168; cv=bggrad(H); ih=372
    im=fill(imgf("serum"),W,ih,va=0.5); cv.alpha_composite(im.convert("RGBA"),(0,0))
    fade=np.zeros((ih,W,4),np.uint8); st=int(ih*0.74)
    for yy in range(st,ih):
        t=(yy-st)/(ih-st); fade[yy,:,:3]=(253,238,228); fade[yy,:,3]=int(min(255,(t**1.2)*320))
    cv.alpha_composite(Image.fromarray(fade),(0,0)); d=ImageDraw.Draw(cv); cx=W//2
    ty=ih+18; spaced(d,cx,ty,"PRODUCT INFO",work(15),ROSE,sp=6); ctext(d,cx,ty+30,"제품 정보",noto(38,b=True),CHAR); ctext(d,cx,ty+88,"VENE 글로우 세럼의 모든 것",noto(16),SOFT)
    IMGH=ty+118
    rows=[("제품명","VENE Glow Serum"),("용량","30ml / 1.01 fl.oz."),("판매가","52,000원"),("주요 기능","톤업 · 광채 부스팅 · 수분 공급"),("핵심 성분","루미 글로우 콤플렉스 (나이아신아마이드 5%)"),("제형","워터리 세럼"),("피부 타입","모든 피부용"),("사용기한","제조일로부터 30개월 / 개봉 후 12개월"),("제조국","대한민국"),("책임판매업자","(주)베네")]
    yt=IMGH+28; card(d,60,yt,W-120,len(rows)*58+24)
    for i,(k,v) in enumerate(rows):
        yy=yt+24+i*58
        if i>0: d.line([(96,yy-2),(W-96,yy-2)],fill=(246,226,230),width=1)
        d.text((96,yy+14),k,font=noto(17,b=True),fill=ROSE); d.text((310,yy+14),v,font=noto(17),fill=CHAR)
    save(cv,"21_spec.png")

def p_faq():
    H=978; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2; wmark(d,"FAQ",y=140,c=(254,248,224))
    y=lhead(d,60,72,"BEFORE YOU BUY","자주 묻는","질문","",sz=42)
    lt(d,60,y+4,"구매 전 궁금한 점을 미리 확인하세요.",noto(18),SOFT)
    qa=[("모든 피부 타입이 써도 되나요?","건성·지성·복합·민감성까지 모든 피부용입니다. 저자극 테스트를 거쳐 예민한 날에도 부담이 적습니다."),
        ("나이아신아마이드 5%는 자극적이지 않나요?","피부과 테스트를 거친 순한 처방으로, 민감성 피부에서도 트러블 없이 사용 가능합니다."),
        ("로즈 크림과 같이 써도 되나요?","세럼 흡수 후 크림으로 마무리하면 광채와 보습을 동시에 챙길 수 있습니다."),
        ("끈적이지 않나요?","워터리 세럼 제형으로 가볍게 흡수되며, 바른 직후 메이크업도 가능합니다."),
        ("언제 효과가 나타나나요?","피부 상태에 따라 다르지만, 보통 2주부터 톤업을 느끼고 4주 후 확실한 변화를 체감합니다.")]
    yy=y+52; f=noto(15); ai=148+d.textlength("A. ",font=noto(15,b=True))
    for q,a in qa:
        words=a.split(" "); line=""; lines=[]
        for wd in words:
            t=(line+" "+wd).strip()
            if d.textlength(t,font=f)<W-256: line=t
            else: lines.append(line); line=wd
        if line: lines.append(line)
        ch=68+len(lines)*28+20; card(d,60,yy,W-120,ch)
        d.ellipse([90,yy+24,126,yy+60],fill=ROSE); ctext(d,108,yy+30,"Q",noto(19,b=True),WHT)
        lt(d,148,yy+28,q,noto(19,b=True),CHAR); ay=yy+70; lt(d,148,ay,"A. ",noto(15,b=True),ROSE2)
        for ln in lines: lt(d,ai,ay,ln,f,SOFT); ay+=28
        yy+=ch+16
    save(cv,"22_faq.png")

def p_care():
    H=762; cv=bggrad(H); d=ImageDraw.Draw(cv); cx=W//2; wmark(d,"GUARANTEE",y=140,c=(254,248,224))
    y=lhead(d,60,72,"SHOP WITH CONFIDENCE","안심하고","구매하세요","",sz=42)
    lt(d,60,y+4,"받으시는 순간까지 꼼꼼하게 챙깁니다.",noto(18),SOFT)
    items=[("정품 보장","공식 정품만 발송합니다"),("안전 포장","파손 없이 꼼꼼하게"),("교환·환불","수령 후 7일 이내 가능"),("배송 안내","평일 14시 이전 당일 출고")]
    bw=(W-120-20)//2; bh=148; x0=60; y0=y+66
    for i,(t,desc) in enumerate(items):
        r=i//2; c=i%2; bx=x0+c*(bw+20); by=y0+r*(bh+20); card(d,bx,by,bw,bh)
        d.ellipse([bx+30,by+38,bx+78,by+86],outline=AMBER,width=2); spark(d,bx+54,by+62,12,AMBER)
        lt(d,bx+98,by+46,t,noto(21,b=True),CHAR); lt(d,bx+98,by+84,desc,noto(14),SOFT)
    by2=y0+2*(bh+20)+6; card(d,60,by2,W-120,84,fc=(255,250,238)); spark(d,100,by2+44,11,AMBER)
    lt(d,130,by2+18,"고객센터 · 평일 10:00–17:00 (점심 12-13시 제외)",noto(17,b=True),CHAR)
    lt(d,130,by2+50,"카카오톡 채널 @VENE 로 편하게 문의하세요",noto(14),SOFT)
    save(cv,"23_care.png")

def p_notice():
    H=988; cv=bggrad(H)
    IMGH=htop(cv,"C4","PRODUCT NOTICE","상품정보 제공고시","안심하고 사용하세요",va=0.4,H=H,imgr=0.4,korsz=40); d=ImageDraw.Draw(cv)
    rows=[("용량","30ml / 1.01 fl.oz."),("제품 주요사양","모든 피부용 워터리 세럼"),("사용기한","제조일로부터 30개월 (개봉 후 12개월)"),("사용방법","토너 후 크림 전, 얼굴에 적당량 펴 바름"),("화장품제조업자","한국콜마(주)"),("책임판매업자","(주)베네"),("제조국","대한민국"),("기능성 여부","해당 없음"),("주의사항","상처·이상 부위 사용 자제, 직사광선 피해 보관")]
    yt=IMGH+24; card(d,60,yt,W-120,len(rows)*56+24)
    for i,(k,v) in enumerate(rows):
        yy=yt+24+i*56
        if i>0: d.line([(96,yy-2),(W-96,yy-2)],fill=(246,226,230),width=1)
        d.text((96,yy+14),k,font=noto(16,b=True),fill=ROSE); d.text((320,yy+14),v,font=noto(16),fill=CHAR)
    save(cv,"25_notice.png")

def p_ingredients():
    H=1112; cv=bggrad(H)
    IMGH=htop(cv,"S3","FULL INGREDIENTS","전성분","맑은 광채를 위한 성분들",va=0.45,H=H,imgr=0.33,korsz=42); d=ImageDraw.Draw(cv); cx=W//2
    cats=[("BASE · 베이스","정제수, 부틸렌글라이콜, 글리세린, 다이프로필렌글라이콜, 1,2-헥산다이올"),
          ("ACTIVE · 핵심 활성","나이아신아마이드, 아스코빌글루코사이드, 소듐하이알루로네이트, 베타글루칸, 판테놀, 알란토인, 아데노신, 글루타치온"),
          ("LUMI GLOW · 시그니처","다마스크장미꽃수, 장미꽃추출물, 글로우펩타이드, 로즈폴리페놀")]
    yy=IMGH+18
    for cat,ing in cats:
        card(d,60,yy,W-120,124); spaced(d,0,yy+18,cat,work(14),ROSE,sp=2,left=92)
        f=noto(16); words=ing.split(", "); line=""; ly=yy+50
        for wd in words:
            t=(line+", "+wd).strip(", ")
            if d.textlength(t,font=f)<W-200: line=t
            else: d.text((92,ly),line,font=f,fill=CHAR); ly+=32; line=wd
        if line: d.text((92,ly),line,font=f,fill=CHAR)
        yy+=140
    full="정제수, 부틸렌글라이콜, 글리세린, 다이프로필렌글라이콜, 나이아신아마이드, 1,2-헥산다이올, 아스코빌글루코사이드, 다마스크장미꽃수, 소듐하이알루로네이트, 베타글루칸, 판테놀, 글루타치온, 알란토인, 아데노신, 장미꽃추출물, 글로우펩타이드, 로즈폴리페놀, 토코페롤, 하이드로제네이티드레시틴, 잔탄검, 카보머, 트로메타민, 다이소듐이디티에이"
    f2=noto(14); ws=full.split(", "); lines=[]; line=""
    for wd in ws:
        t=(line+", "+wd).strip(", ")
        if d.textlength(t,font=f2)<W-184: line=t
        else: lines.append(line); line=wd
    if line: lines.append(line)
    ch=56+len(lines)*30+14; card(d,60,yy,W-120,ch,fc=(255,250,240))
    spaced(d,0,yy+18,"전성분 전문",work(14),ROSE,sp=2,left=92); ly=yy+50
    for ln in lines: d.text((92,ly),ln,font=f2,fill=SOFT); ly+=30
    yy+=ch+20
    ctext(d,cx,yy,"※ 본 상세페이지는 예시로 생성되었습니다 — 실제 데이터·인증·법정정보로 교체 후 사용하세요",workr(13),(176,122,130))
    save(cv,"26_ingredients.png")

def p_cta():
    H=1120; imgH=int(H*0.66); cv=Image.new("RGBA",(W,H),(44,28,34,255))
    photo=fill(imgf("A"),W,imgH,va=0.12).convert("RGBA")
    fd=np.zeros((imgH,W,4),np.uint8); st=int(imgH*0.58)
    for y in range(st,imgH):
        t=(y-st)/(imgH-st); fd[y,:,:3]=(44,28,34); fd[y,:,3]=int(min(255,(t**1.15)*300))
    photo.alpha_composite(Image.fromarray(fd)); cv.alpha_composite(photo,(0,0))
    d=ImageDraw.Draw(cv); cx=W//2; y0=imgH
    ctext(d,cx,y0-28,"피부는 지금, 빛을 기다리고 있습니다",noto(25,b=True),LT)
    logo(cv,cx,y0+34,182,light=True); d=ImageDraw.Draw(cv)
    ctext(d,cx,y0+232,"오늘부터, 더 맑게 빛나세요",noto(20,b=True),LT)
    spaced(d,cx,y0+280,"Glow Serum  ·  30ml  ·  52,000원",work(14),LTS,sp=1)
    save(cv,"24_cta.png")

# ── EXECUTE ────────────────────────────────────────────────────
for f in glob.glob(os.path.join(OUT,"*.png")):
    if os.path.basename(f)[0].isdigit(): os.remove(f)
for fn in [p01,p_story,p02,p03,p04,p_niacinamide,p_vitc,p_glow,p_ha,p_prod,p_compare,p_clinical,p_ba,p_survey,p_review,p05,p_texture,p_clean,p_cert,p_howto,p_skintype,p_set,p_spec,p_faq,p_care,p_notice,p_ingredients,p_cta]:
    fn(); print(fn.__name__,"ok")
print("ALL DONE")
