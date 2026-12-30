#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, textwrap

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = BASE
INK = (16,20,24); MUTED=(95,107,122); BLUE=(37,99,235); VIOLET=(124,58,237)
PINK=(236,72,153); WHITE=(255,255,255); GREEN=(22,163,74); LINE=(228,231,236)

def font(name, size, weight=700):
    p = os.path.join(BASE,'fonts', name)
    f = ImageFont.truetype(p, size)
    try:
        if name=='Manrope.ttf': f.set_variation_by_axes([weight])
        else: f.set_variation_by_axes([14, weight])
    except Exception: pass
    return f
def M(s,w=800): return font('Manrope.ttf',s,w)
def I(s,w=500): return font('Inter.ttf',s,w)

def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def bg(w,h):
    img = Image.new('RGB',(w,h),(247,247,244))
    d = ImageDraw.Draw(img,'RGBA')
    # vertical light gradient
    for y in range(h):
        t=y/h
        c=lerp((238,242,255),(247,247,244),min(1,t*1.4))
        d.line([(0,y),(w,y)],fill=c)
    # soft blobs
    blob=Image.new('RGBA',(w,h),(0,0,0,0)); bd=ImageDraw.Draw(blob)
    bd.ellipse([-w*0.35,-h*0.18,w*0.55,h*0.28],fill=(124,58,237,70))
    bd.ellipse([w*0.55,-h*0.12,w*1.35,h*0.32],fill=(37,99,235,60))
    bd.ellipse([w*0.45,h*0.78,w*1.3,h*1.18],fill=(236,72,153,42))
    blob=blob.filter(ImageFilter.GaussianBlur(120))
    img.paste(Image.alpha_composite(img.convert('RGBA'),blob).convert('RGB'),(0,0))
    d=ImageDraw.Draw(img,'RGBA')
    # top accent gradient bar
    for x in range(w):
        t=x/w; c=lerp(BLUE,VIOLET,t) if t<0.6 else lerp(VIOLET,PINK,(t-0.6)/0.4)
        d.line([(x,0),(x,14)],fill=c)
    return img

def wrap(draw, text, fnt, maxw):
    words=text.split(); lines=[]; cur=''
    for wd in words:
        trial=(cur+' '+wd).strip()
        if draw.textlength(trial,font=fnt)<=maxw: cur=trial
        else:
            if cur: lines.append(cur)
            cur=wd
    if cur: lines.append(cur)
    return lines

def text_block(d, xy, text, fnt, fill, maxw, leading=1.12, align='left'):
    x,y=xy; lines=wrap(d,text,fnt,maxw)
    asc,desc=fnt.getmetrics(); lh=int((asc+desc)*leading)
    for ln in lines:
        tw=d.textlength(ln,font=fnt)
        tx=x if align=='left' else x+(maxw-tw)/2
        d.text((tx,y),ln,font=fnt,fill=fill)
        y+=lh
    return y

def pill(d, x,y, label, fill=INK, fg=WHITE, fnt=None, pad_x=34, h=64):
    fnt=fnt or I(30,650); tw=d.textlength(label,font=fnt)
    d.rounded_rectangle([x,y,x+tw+pad_x*2,y+h],radius=h//2,fill=fill)
    d.text((x+pad_x,y+h/2),label,font=fnt,fill=fg,anchor='lm')
    return x+tw+pad_x*2

def eyebrow(d,x,y,label):
    d.ellipse([x,y+8,x+18,y+26],fill=GREEN)
    d.text((x+32,y),label.upper(),font=I(28,700),fill=BLUE)
    return y+52

def footer(d,w,h,left,right=None):
    y=h-118
    d.line([(72,y-28),(w-72,y-28)],fill=LINE,width=2)
    d.text((72,y),left,font=M(34,800),fill=INK)
    if right:
        tw=d.textlength(right,font=I(30,600))
        d.text((w-72-tw,y+4),right,font=I(30,600),fill=MUTED)

def phone(img,cx,cy,pw,ph, title_lines, sub, price=None, label='PRESENTE DIGITAL', tfs=58):
    d=ImageDraw.Draw(img,'RGBA')
    x0,y0=cx-pw//2,cy-ph//2; x1,y1=x0+pw,y0+ph
    # shadow
    sh=Image.new('RGBA',img.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0+18,y0+26,x1+18,y1+26],radius=54,fill=(16,20,24,55))
    sh=sh.filter(ImageFilter.GaussianBlur(24)); img.paste(Image.alpha_composite(img.convert('RGBA'),sh).convert('RGB'),(0,0))
    d=ImageDraw.Draw(img,'RGBA')
    d.rounded_rectangle([x0,y0,x1,y1],radius=54,fill=INK)
    # screen gradient
    scr=Image.new('RGB',(pw-28,ph-28))
    for yy in range(ph-28):
        t=yy/(ph-28); c=lerp((30,16,61),(88,28,77),t)
        ImageDraw.Draw(scr).line([(0,yy),(pw-28,yy)],fill=c)
    mask=Image.new('L',(pw-28,ph-28),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,pw-28,ph-28],radius=42,fill=255)
    img.paste(scr,(x0+14,y0+14),mask)
    d=ImageDraw.Draw(img,'RGBA')
    d.rounded_rectangle([cx-70,y0+30,cx+70,y0+58],radius=14,fill=(0,0,0,180))
    tx=x0+48; ty=y0+88; maxw=pw-96
    d.text((tx,ty),label,font=I(24,700),fill=(251,207,232)); ty+=46
    for ln in title_lines:
        ty=text_block(d,(tx,ty),ln,M(tfs,800),WHITE,maxw,1.05)+6
    ty+=10
    ty=text_block(d,(tx,ty),sub,I(29,500),(233,213,255),maxw,1.3)
    if price:
        ty+=24; pill(d,tx,ty,price,fill=WHITE,fg=(131,24,67),fnt=M(30,800),h=62)
    # heart drawn
    hx,hy=x1-120,y1-150; r=34
    d.ellipse([hx-r,hy-r,hx,hy],fill=(255,255,255,70)); d.ellipse([hx,hy-r,hx+r,hy],fill=(255,255,255,70))
    d.polygon([(hx-r+4,hy-6),(hx+r-4,hy-6),(hx,hy+r+22)],fill=(255,255,255,70))
    return d

def checklist(d,x,y,items,maxw,item_h=104,fs=40):
    for it in items:
        d.rounded_rectangle([x,y,x+maxw,y+item_h-18],radius=22,fill=WHITE,outline=LINE,width=2)
        d.ellipse([x+28,y+22,x+70,y+64],fill=(220,252,231))
        d.line([(x+38,y+43),(x+47,y+53),(x+62,y+33)],fill=GREEN,width=6,joint='curve')
        # vertical center text (wrap if needed)
        lines=wrap(d,it,M(fs,750),maxw-130)
        asc,desc=M(fs,750).getmetrics(); lh=int((asc+desc)*1.08)
        ty=y+(item_h-18-lh*len(lines))/2
        for ln in lines:
            d.text((x+96,ty),ln,font=M(fs,750),fill=INK); ty+=lh
        y+=item_h
    return y

def save(img,name):
    img.save(os.path.join(OUT,name),'PNG')
    print(name, img.size)

W=1080
# FEED 1
img=bg(W,1350); d=ImageDraw.Draw(img,'RGBA'); x=72; maxw=W-144
y=eyebrow(d,x,84,'Gabriel Rufino — Dev • Fortaleza')
y=text_block(d,(x,y+36),'Teu negócio ainda depende só do Instagram?',M(86,800),INK,maxw,1.04)
y=text_block(d,(x,y+34),'Site direto ao ponto: entrou, entendeu, chamou no WhatsApp.',I(42,500),MUTED,maxw,1.3)
y+=48; pill(d,x,y,'Ver meu trabalho',fill=INK,fnt=M(34,800),h=76)
_end=pill(d,x+390,y,'Link na bio',fill=WHITE,fg=INK,fnt=M(34,800),h=76)
d.rounded_rectangle([x+390,y,_end,y+76],radius=38,outline=LINE,width=2)
# mini browser card
cy=y+132
d.rounded_rectangle([x,cy,W-x,cy+272],radius=28,fill=WHITE,outline=LINE,width=2)
for i,c in enumerate([(248,113,113),(251,191,36),(52,211,153)]):
    d.ellipse([x+36+i*44,cy+32,x+62+i*44,cy+58],fill=c)
d.rounded_rectangle([x+36,cy+92,x+560,cy+128],radius=18,fill=(238,242,255))
d.text((x+60,cy+98),'rufino-dev.vercel.app',font=I(26,600),fill=MUTED)
d.text((x+36,cy+150),'Sites e produtos digitais',font=M(42,800),fill=INK)
d.text((x+36,cy+204),'feitos para vender.',font=M(42,800),fill=VIOLET)
footer(d,W,1350,'rufino-dev.vercel.app','Link na bio')
save(img,'feed-01-apresentacao.png')

# FEED 2
img=bg(W,1350); d=ImageDraw.Draw(img,'RGBA')
y=eyebrow(d,x,84,'Presente digital pra casal')
y=text_block(d,(x,y+30),'Flores murcham. Isso aqui fica pra sempre.',M(84,800),INK,maxw,1.05)
y=text_block(d,(x,y+28),'Presente digital pra casal: fotos, carta e a história de vocês num link só.',I(40,500),MUTED,maxw,1.3)
d=phone(img,W//2,862,470,520,['Pra pessoa','que mudou','meus dias.'],'Fotos, mensagem e contador de vocês.',price='A partir de R$ 19,90',tfs=50)
footer(d,W,1350,'rufino-dev.vercel.app','Link na bio')
save(img,'feed-02-presente.png')

# FEED 3
img=bg(W,1350); d=ImageDraw.Draw(img,'RGBA')
y=eyebrow(d,x,84,'Gabriel Rufino — Fortaleza')
y=text_block(d,(x,y+30),'O que eu faço',M(96,800),INK,maxw,1.05)
y=text_block(d,(x,y+24),'Serviços e produtos pra tirar tua ideia do papel.',I(40,500),MUTED,maxw,1.3)
y=checklist(d,x,y+54,['Sites e páginas que vendem','Vídeo e conteúdo pra redes','Ferramentas e automação com IA','Presente digital pra casal'],maxw,item_h=122,fs=42)
footer(d,W,1350,'Orçamento no WhatsApp','rufino-dev.vercel.app')
save(img,'feed-03-servicos.png')

# STORIES (safe top ~220, bottom ~300)
def story_base():
    img=bg(W,1920); return img, ImageDraw.Draw(img,'RGBA')
def story_footer(d,label='rufino-dev.vercel.app'):
    tw=d.textlength(label,font=M(34,800))
    d.text(((W-tw)/2,1920-210),label,font=M(34,800),fill=MUTED)

# S1
img,d=story_base()
y=eyebrow(d,x,250,'Pergunta rápida')
y=text_block(d,(x,y+40),'Teu cliente te acha onde?',M(104,800),INK,maxw,1.05)
y=text_block(d,(x,y+36),'Só no Instagram ou no Google também?',I(44,500),MUTED,maxw,1.3)
# poll space placeholder
py=y+110
d.rounded_rectangle([x,py,W-x,py+360],radius=32,fill=(255,255,255,150),outline=LINE,width=3)
d.text((W//2,py+180),'espaço pra enquete',font=I(36,600),fill=MUTED,anchor='mm')
story_footer(d); save(img,'story-01-gancho.png')

# S2
img,d=story_base()
y=eyebrow(d,x,250,'Pensa nisso')
y=text_block(d,(x,y+40),'Instagram é alugado. Site é teu.',M(104,800),INK,maxw,1.06)
y=text_block(d,(x,y+44),'Alcance cai. Conta pode cair. Teu site fica trabalhando por ti 24h.',I(46,500),MUTED,maxw,1.35)
y+=70; pill(d,x,y,'Teu vendedor 24h',fill=VIOLET,fnt=M(36,800),h=80)
story_footer(d); save(img,'story-02-problema.png')

# S3
img,d=story_base()
y=eyebrow(d,x,240,'Meu site novo')
y=text_block(d,(x,y+34),'Meus projetos tão aqui',M(96,800),INK,maxw,1.05)
d=phone(img,W//2,1030,540,760,['Sites e','produtos','digitais'],'Feitos para vender. Serviços, projetos e presentes pra casal.',price='rufino-dev.vercel.app',label='RUFINO-DEV')
# link sticker space
py=1460
d.rounded_rectangle([x+120,py,W-x-120,py+120],radius=60,fill=(255,255,255,160),outline=LINE,width=3)
d.text((W//2,py+60),'sticker de link aqui',font=I(36,600),fill=MUTED,anchor='mm')
story_footer(d); save(img,'story-03-site.png')

# S4
img,d=story_base()
y=eyebrow(d,x,250,'Serviços')
y=text_block(d,(x,y+36),'Faço:',M(110,800),INK,maxw,1.05)
y=checklist(d,x,y+60,['Sites e páginas que vendem','Vídeo e conteúdo pra redes','Ferramentas com IA','Presente digital pra casal'],maxw,item_h=136,fs=44)
story_footer(d); save(img,'story-04-servicos.png')

# S5
img,d=story_base()
y=eyebrow(d,x,250,'Bora tirar do papel?')
y=text_block(d,(x,y+40),'Quer um pra ti?',M(116,800),INK,maxw,1.05)
y=text_block(d,(x,y+40),'Responde SITE que eu passo o orçamento',I(48,600),MUTED,maxw,1.32)
py=y+110
d.rounded_rectangle([x,py,W-x,py+340],radius=32,fill=(255,255,255,150),outline=LINE,width=3)
d.text((W//2,py+170),'caixinha / sticker aqui',font=I(36,600),fill=MUTED,anchor='mm')
story_footer(d); save(img,'story-05-chamada.png')
print('done')
