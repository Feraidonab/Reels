# Writes index.html and compositions/ from tools/timing.json. Shot = (picture, start, focus x,y in 720x1280 picture space, zoom from->to, screen y of the focus).
import json,re,os,random
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=json.load(open(root+'/tools/timing.json')); T=J['total']; random.seed(4)
SC={}
for l in J['lines']: SC.setdefault(l['scene'],[]).append(l)
names=list(SC); LEAD={'press':.12,'faces':.32,'door':.75}   # picture (and its sound) arrives this long before the voice
st=[0]+[round(SC[n][0]['start']-LEAD.get(n,.08),2) for n in names[1:]]+[T]
FL=round(SC['swap'][4]['end']+.75,2)            # the flash: the swap itself
st[names.index('wake')]=FL
W={n:(st[i],round(st[i+1]-st[i],2)) for i,n in enumerate(names)}
s=lambda n,i,c=0:round(max(0,SC[n][i]['caps'][c][1]-W[n][0]-.06),2)
e=lambda n,i:round(SC[n][i]['end']-W[n][0],2)
ab=lambda n,x:round(W[n][0]+x,2)
P,SW,WK,WA,CA,SF,DI,WT,FA,MI,DO,PH,CH='00-press 01-swap 02-wake 03-watches 04-cars 05-staff 06-dinner 07-watch 08-faces 09-mirror 10-door 11-phone 12-choice'.split()
SH={
'hook':[(FA,0,360,500,1,1.06,800),(FA,.42,85,480,2.3,2.4,680),(FA,.62,660,330,2.2,2.3,680),(FA,.82,95,215,2.4,2.5,680),(FA,1.02,370,560,1.15,1.3,760)],
'press':[(P,0,358,440,1.25,1.4,680),(P,s('press',0,1),358,640,1.8,2.0,720)],
'swap':[(SW,0,505,135,2.0,2.15,640),(SW,s('swap',1),340,1070,1.5,1.75,1000),(SW,s('swap',2),405,310,2.0,2.2,640),(SW,s('swap',3),360,440,2.5,2.5,960),(SW,s('swap',3,2),490,375,2.3,2.6,680),(SW,e('swap',4)+.1,360,440,2.5,2.5,960)],
'wake':[(WK,0,375,420,2.4,2.2,680),(WK,s('wake',1),375,560,1,1.1,840),(WK,s('wake',1,1),300,900,1.6,1.75,900),(WK,s('wake',2),380,410,1.8,1.95,660),(WK,s('wake',2,1),600,400,1.4,1.55,700)],
'watches':[(WA,0,300,480,1,1.12,760),(WA,s('watches',0,1),410,360,1.9,2.05,660),(WA,s('watches',1),620,360,2.0,2.2,660),(WA,s('watches',1)+.65,270,310,1.7,1.85,660)],
'cars':[(CA,0,320,500,1,1.1,760),(CA,s('cars',0,1),620,690,1.9,2.05,760),(CA,e('cars',0)+.05,130,1120,1.7,1.9,1000),(CA,e('cars',0)+.75,320,265,1.7,1.9,660)],
'staff':[(SF,0,380,520,1,1.08,800),(SF,s('staff',0,1),560,560,1.6,1.75,720),(SF,s('staff',0,2),440,560,2.0,2.15,700),(SF,s('staff',1),620,500,1.8,1.95,680),(SF,s('staff',2),200,225,1.7,1.85,660),(SF,s('staff',3),200,225,2.3,2.45,660)],
'dinner':[(DI,0,340,1100,1.6,1.7,1000),(DI,s('dinner',0,1),80,290,2.1,2.25,660),(DI,s('dinner',0,2),525,540,2.0,2.15,700),(DI,s('dinner',1),340,520,1,1.1,760),(DI,s('dinner',1,1),290,370,1.7,1.85,660),(DI,e('dinner',1)+.25,480,330,1.6,1.7,680)],
'watch':[(WT,0,400,500,1,1.08,760),(WT,s('watch',0,1),420,400,1.5,1.62,660),(WT,s('watch',1),487,800,2.1,2.3,760),(WT,e('watch',1)+.1,487,800,2.9,3.1,760),(WT,s('watch',2),420,410,1.6,1.8,660)],
'chef':[(SF,0,430,540,2.2,2.3,700),(SF,s('chef',1),425,545,2.6,2.8,680),(SF,s('chef',2),380,520,1,1.08,800)],
'stop':[(DI,0,390,330,1.9,1.95,680),(DI,e('stop',0)+.1,290,370,1.5,1.52,680),(SF,s('stop',1),560,540,1.6,1.7,700),(SF,s('stop',1,1),600,500,2.1,2.25,680),(FA,s('stop',1,2),560,350,2.0,2.15,680),(FA,s('stop',1,3),370,250,1.7,1.85,700)],
'faces':[(FA,0,360,520,1.12,1,800),(FA,s('faces',0,1),85,480,2.4,2.6,680),(FA,s('faces',1),380,600,1.8,2.0,700),(FA,e('faces',1)+.05,360,520,1,1.1,800)],
'mirror':[(MI,0,360,520,1,1.08,780),(MI,s('mirror',0,1),530,370,1.8,1.95,680),(MI,s('mirror',0,2),390,250,1.9,2.1,680),(MI,e('mirror',0)+.1,530,370,2.2,2.5,680),(MI,s('mirror',1),270,390,1.6,1.9,680)],
'door':[(DO,0,335,680,1.8,1.95,740),(DO,s('door',0,1),360,520,1,1.12,780),(DO,s('door',1),580,430,1.7,1.9,700),(DO,s('door',2),315,340,2.1,2.4,660),(DO,s('door',3),500,1010,1.7,1.85,900)],
'phone':[(PH,0,535,745,1.7,1.8,760),(PH,s('phone',1),400,460,1,1.1,740),(PH,s('phone',2),430,360,1.6,1.75,680),(PH,s('phone',3),535,745,2.2,2.5,740)],
'choice':[(CH,0,360,520,1,1.06,800),(CH,s('choice',0)+.45,130,380,1.7,1.85,680),(CH,s('choice',0,1),370,360,1.8,1.95,660),(CH,s('choice',1),600,480,1.6,1.75,700),(CH,s('choice',1,1),640,1070,1.9,2.05,960)],
'end':[(CH,0,370,370,1.15,1.3,470)]}
def mv(cx,cy,z,ty,free=False):
    c=(lambda v,lo:round(v,1)) if free else (lambda v,lo:round(min(0,max(lo,v)),1))
    return c(540-cx*1.5*z,1080-1080*z),c(ty-cy*1.5*z,1920-1920*z)
CSS='''    #root { position: absolute; inset: 0; overflow: hidden; background: #07070d; }
    .stage, .mv, .pun, .shot { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
    .stage { scale: 1.06; } .shot { overflow: hidden; } .mv { transform-origin: 0 0; } .mv img { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
'''
SPIN={('swap',3):(0,-200,'power2.in'),('swap',5):(0,1080,'power3.in')}
def scene(n,css='',html='',js='',inside=lambda i:''):
    D=W[n][1]; h='';j='';S=SH[n]
    for i,(im,a,cx,cy,z0,z1,ty) in enumerate(S):
        a=0 if i==0 else round(a,2); b=round(S[i+1][1],2) if i+1<len(S) else D; d=round(b-a,2); assert d>.1,(n,i,d); sp=SPIN.get((n,i))
        h+=f'      <div id="{n}-s{i+1}" class="shot clip" data-start="{a}" data-duration="{d}" data-track-index="0"><div id="{n}-p{i+1}" class="pun" data-layout-allow-overflow><div id="{n}-m{i+1}" class="mv" data-layout-allow-overflow><img id="{n}-i{i+1}" src="assets/img/{im}.jpg" alt="" />{inside(i)}</div></div></div>\n'
        x0,y0=mv(cx,cy,z0,ty,sp);x1,y1=mv(cx,cy,z1,ty,sp)
        j+=f'    tl.fromTo("#{n}-m{i+1}", {{ x: {x0}, y: {y0}, scale: {z0} }}, {{ x: {x1}, y: {y1}, scale: {z1}, duration: {d}, ease: "none" }}, {a});\n'
        if sp: j+=f'    tl.fromTo("#{n}-p{i+1}", {{ rotation: {sp[0]}, transformOrigin: "540px 960px" }}, {{ rotation: {sp[1]}, duration: {d}, ease: "{sp[2]}" }}, {a});\n    tl.fromTo("#{n}-p{i+1}", {{ filter: "blur(0px)" }}, {{ filter: "blur({14 if i==5 else 5}px)", duration: {d}, ease: "power3.in" }}, {a});\n'
        elif not(i==0 and n in('hook','wake')): j+=f'    tl.fromTo("#{n}-p{i+1}", {{ scale: 1.1, transformOrigin: "540px {ty}px" }}, {{ scale: 1, duration: {min(.24,d)}, ease: "expo.out" }}, {a});\n'
    open(f'{root}/compositions/{n}.html','w').write(f'<template>\n  <style>\n{CSS}{css}  </style>\n  <div id="root" data-composition-id="{n}" data-width="1080" data-height="1920">\n    <div id="{n}-stage" class="stage" data-layout-allow-overflow>\n{h}    </div>\n{html}  </div>\n  <script>\n    const tl = gsap.timeline({{ paused: true }});\n{j}{js}    window.__timelines["{n}"] = tl;\n  </script>\n</template>\n')
def pulse(id,at,dur,lo,hi,half):
    return f'    tl.fromTo("{id}", {{ opacity: {lo} }}, {{ opacity: {hi}, duration: {half}, repeat: {max(1,int(dur/half)-1)}, yoyo: true, ease: "sine.inOut" }}, {round(at,2)});\n'
def shake(n,at,amp,k=5):
    return ''.join(f'    tl.to("#{n}-stage", {{ x: {round(a*amp,1)}, y: {round(-a*amp*.6,1)}, duration: 0.04, ease: "none" }}, {round(at+i*.04,3)});\n' for i,a in enumerate([1,-.8,.55,-.3,0]))
def rumble(n,at,end,a0,a1):
    o='';x=at
    while x<end-.05:
        g=a0+(a1-a0)*(x-at)/(end-at); o+=f'    tl.to("#{n}-stage", {{ x: {random.uniform(-g,g):.1f}, y: {random.uniform(-g,g):.1f}, duration: 0.05, ease: "none" }}, {x:.2f});\n'; x+=.05
    return o+f'    tl.set("#{n}-stage", {{ x: 0, y: 0 }}, {end:.2f});\n'
glow=lambda id,c,x,y,r:f'    #{id} {{ position: absolute; inset: 0; opacity: 0; background: radial-gradient(circle {r}px at {x}px {y}px, {c}, transparent); mix-blend-mode: screen; }}\n'
div=lambda id:f'    <div id="{id}"></div>\n'
D=lambda n:W[n][1]
scene('hook','''    #hook-tag { position: absolute; left: 190px; top: 300px; width: 700px; } #hook-tag-in { padding: 18px 0; border-radius: 48px; background: rgba(8,6,15,.86); text-align: center; color: #ffd9a0; font: 600 54px Outfit, sans-serif; }
    #hook-red { position: absolute; inset: 0; background: rgba(190,10,20,.55); mix-blend-mode: multiply; opacity: 0; }
''',div('hook-red')+f'    <div id="hook-tag" class="clip" data-start="0" data-duration="{D("hook")}" data-track-index="1"><div id="hook-tag-in">Tomorrow’s You: Part 2</div></div>\n',
 ''.join(f'    tl.set("#hook-red", {{ opacity: {o} }}, {x});\n' for x,o in((.42,1),(.5,0),(.62,1),(.7,0),(.82,1),(.9,0),(1.02,1),(1.1,0)))+rumble('hook',.4,1.3,8,18))
pr=round(e('press',0)-.3,2)
scene('press','''    #press-btn { position: absolute; left: 180px; top: 800px; width: 720px; height: 180px; } #press-btn-in { width: 100%; height: 100%; border-radius: 90px; background: #ffbe4d; color: #1a0f00; box-shadow: 0 0 90px rgba(255,180,60,.7); display: flex; align-items: center; justify-content: center; font: 400 100px "Archivo Black", sans-serif; letter-spacing: .04em; }
''',f'    <div id="press-btn" class="clip" data-start="{s("press",0,1)}" data-duration="{round(D("press")-s("press",0,1),2)}" data-track-index="1"><div id="press-btn-in">SWAP</div></div>\n',
 f'''    tl.fromTo("#press-btn-in", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.22, ease: "back.out(1.6)" }}, {s('press',0,1)});
    tl.to("#press-btn-in", {{ scale: 0.86, backgroundColor: "#fff3d0", duration: 0.09, ease: "power3.in" }}, {round(pr+.35,2)});
    tl.to("#press-btn-in", {{ scale: 1, backgroundColor: "#ffbe4d", duration: 0.18, ease: "power3.out" }}, {round(pr+.44,2)});
''')
g=lambda i:(e('swap',i))
scene('swap','    #swap-dark { position: absolute; inset: 0; background: #020208; opacity: 0; }\n'+glow('swap-gold','rgba(255,190,70,.5)',540,960,1100),div('swap-gold')+div('swap-dark'),
 ''.join(f'    tl.set("#swap-dark", {{ opacity: {o} }}, {x+e("swap",0)-.05:.2f});\n' for x,o in((0,.85),(.07,.2),(.14,.9),(.24,.3),(.32,.93)))+f'    tl.to("#swap-dark", {{ opacity: 0, duration: 0.12 }}, {s("swap",1)});\n'
 +pulse('#swap-gold',s('swap',1),D('swap')-s('swap',1),.1,.8,.3)+rumble('swap',s('swap',1),D('swap')-.02,14,30))
scene('wake',glow('wake-sun','rgba(255,220,150,.35)',860,480,900),div('wake-sun'),pulse('#wake-sun',0,D('wake'),.4,1,1.0)+f'    tl.fromTo("#wake-m1", {{ filter: "blur(26px)" }}, {{ filter: "blur(0px)", duration: 0.9, ease: "power2.out" }}, 0);\n')
scene('watches',glow('watches-gold','rgba(255,200,90,.3)',900,700,700),div('watches-gold'),pulse('#watches-gold',0,D('watches'),.2,1,.5))
scene('cars','','',rumble('cars',e('cars',0)+.05,D('cars'),5,9))
scene('staff',glow('staff-glow','rgba(255,205,120,.26)',600,250,800),div('staff-glow'),pulse('#staff-glow',0,D('staff'),.2,1,.8))
scene('dinner',glow('dinner-glow','rgba(255,190,90,.34)',540,900,900),div('dinner-glow'),pulse('#dinner-glow',0,D('dinner'),.2,1,.45))
# watch: a red second hand drawn over the dial, stepping backwards
hand=lambda i:'<svg class="dial" id="watch-dial'+str(i)+'" viewBox="-100 -100 200 200"><g id="watch-hand'+str(i)+'"><path d="M0 18V-74" stroke="#ff2d2d" stroke-width="7" stroke-linecap="round" /><circle r="8" fill="#ff2d2d" /></g></svg>' if i in(2,3) else ''
hj='';tk=0
for i in(2,3):
    a=SH['watch'][i][1];b=SH['watch'][i+1][1];x=a;hj+=f'    tl.set("#watch-hand{i}", {{ rotation: {-tk*12}, svgOrigin: "0 0" }}, 0);\n'
    while x<b-.08: tk+=1; hj+=f'    tl.to("#watch-hand{i}", {{ rotation: {-tk*12}, svgOrigin: "0 0", duration: 0.07, ease: "back.out(3)" }}, {x:.2f});\n'; x+=.21
scene('watch','    .dial { position: absolute; left: 625px; top: 1093px; width: 208px; height: 208px; overflow: visible; transform: rotate(9deg) scaleY(.46); }\n    #watch-dark { position: absolute; inset: 0; background: radial-gradient(circle 800px at 540px 760px, transparent 30%, rgba(3,2,14,.85)); opacity: 0; }\n',div('watch-dark'),hj+f'    tl.fromTo("#watch-dark", {{ opacity: 0 }}, {{ opacity: 1, duration: {D("watch")-.5:.2f}, ease: "power1.in" }}, 0.3);\n',hand)
scene('chef','    #chef-night { position: absolute; inset: 0; background: #1c2a78; mix-blend-mode: multiply; opacity: .55; }\n    #chef-dim { position: absolute; inset: 0; background: rgba(3,4,20,.22); opacity: 0; }\n',div('chef-night')+div('chef-dim'),f'    tl.fromTo("#chef-night", {{ opacity: 0.55 }}, {{ opacity: 0.8, duration: 0.1 }}, {s("chef",2)});\n    tl.fromTo("#chef-dim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, {s("chef",2)});\n')
scene('stop','    #stop-dark { position: absolute; inset: 0; background: #0a0d2c; mix-blend-mode: multiply; opacity: 0; }\n',div('stop-dark'),f'    tl.fromTo("#stop-dark", {{ opacity: 0 }}, {{ opacity: 0.72, duration: 0.5, ease: "power2.in" }}, {e("stop",0)-.5:.2f});\n    tl.to("#stop-dark", {{ opacity: 0.45, duration: 0.1 }}, {s("stop",1)});\n'+''.join(shake('stop',s('stop',1,c)+.02,9) for c in(1,2,3)))
scene('faces',glow('faces-red','rgba(255,20,30,.3)',540,700,1100),div('faces-red'),pulse('#faces-red',0,D('faces'),.1,1,.25)+shake('faces',.02,30)+shake('faces',s('faces',1)+.05,18))
bg=[e('mirror',0)+x for x in(.03,.27,.51,.78,1.0,1.2)]
scene('mirror',glow('mirror-flash','rgba(255,255,255,.5)',740,480,700),div('mirror-flash'),''.join(shake('mirror',x,24+4*i)+f'    tl.set("#mirror-flash", {{ opacity: 0.75 }}, {x:.2f});\n    tl.to("#mirror-flash", {{ opacity: 0, duration: 0.16 }}, {x+.02:.2f});\n' for i,x in enumerate(bg)))
scene('door','','',shake('door',s('door',2)+.02,20)+shake('door',s('door',2)+.35,20)+shake('door',s('door',2)+.65,26))
bz=e('phone',0)+.05
scene('phone',glow('phone-red','rgba(255,20,20,.45)',800,1100,900),div('phone-red'),pulse('#phone-red',0,D('phone'),.1,1,.3)+rumble('phone',bz,bz+.42,9,9)+rumble('phone',bz+.6,bz+1.02,9,9))
scene('choice',glow('choice-gold','rgba(255,190,60,.34)',100,700,800)+glow('choice-blue','rgba(70,120,255,.3)',1000,800,800),div('choice-gold')+div('choice-blue'),pulse('#choice-gold',0,s('choice',1),.2,1,.4)+f'    tl.to("#choice-gold", {{ opacity: 0, duration: 0.1 }}, {s("choice",1)});\n'+pulse('#choice-blue',s('choice',1),D('choice')-s('choice',1),.2,1,.4))
dE=D('end'); b2=.45
scene('end','''    #end-dim { position: absolute; inset: 0; background: linear-gradient(rgba(5,5,14,.1), rgba(5,5,14,.15) 30%, rgba(5,5,14,.8) 42%, rgba(5,5,14,.9)); }
    .btn { position: absolute; left: 150px; width: 780px; height: 210px; }
    .btn div { width: 100%; height: 100%; border-radius: 105px; display: flex; align-items: center; justify-content: center; font: 400 116px "Archivo Black", sans-serif; letter-spacing: .03em; }
    #end-stay { top: 710px; } #end-stay-in { background: #ffbe4d; color: #1a0f00; box-shadow: 0 0 90px rgba(255,180,60,.65); }
    #end-back { top: 960px; } #end-back-in { background: #c4161f; color: #fff; box-shadow: 0 0 90px rgba(220,20,30,.65); }
    #end-bar { position: absolute; left: 180px; top: 1208px; width: 720px; height: 16px; } #end-bar-bg { position: absolute; inset: 0; border-radius: 8px; background: rgba(255,255,255,.18); overflow: hidden; } #end-bar-in { width: 100%; height: 100%; background: #fff; transform-origin: 0 50%; }
''',f'''    <div id="end-dim"></div>
    <div id="end-stay" class="btn clip" data-start="0" data-duration="{dE}" data-track-index="1"><div id="end-stay-in">STAY</div></div>
    <div id="end-back" class="btn clip" data-start="{b2}" data-duration="{round(dE-b2,2)}" data-track-index="2"><div id="end-back-in">GO BACK</div></div>
    <div id="end-bar" class="clip" data-start="0.8" data-duration="{round(dE-.8,2)}" data-track-index="3"><div id="end-bar-bg"><div id="end-bar-in"></div></div></div>
''',f'''    tl.fromTo("#end-stay-in", {{ scale: 0.5, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.26, ease: "back.out(1.7)" }}, 0);
    tl.fromTo("#end-back-in", {{ scale: 0.5, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.26, ease: "back.out(1.7)" }}, {b2});
    tl.fromTo("#end-bar-in", {{ scaleX: 1 }}, {{ scaleX: 0, duration: {dE-1.3:.2f}, ease: "none" }}, 0.8);
    tl.to("#end-stay-in", {{ scale: 1.05, duration: 0.3, repeat: {int((dE-1)/.3)-1}, yoyo: true, ease: "sine.inOut" }}, 0.8);
    tl.to("#end-back-in", {{ scale: 1.05, duration: 0.3, repeat: {int((dE-1.3)/.3)-1}, yoyo: true, ease: "sine.inOut" }}, 1.1);
''')
# captions: same look as Part 1; Leo's own lines are blue
C=[(c,l['who']) for l in J['lines'] for c in l['caps']]; h=j=''
for i,((x,a,b),who) in enumerate(C,1):
    a=0 if i==1 else round(a-.04,2); nx=round(C[i][0][1]-.04,2) if i<len(C) else T; b=min(nx,round(b+.3,2),T)
    if a<FL<b: b=FL
    x=re.sub(r'\*(.+?)\*',r'<b>\1</b>',x).replace("'",'’'); k=' leo' if who=='L' else ' big' if x in('<b>RUN!</b>','<b>YOURS.</b>”','“<b>DONE.</b>”') else ''
    h+=f'    <div id="cap-{i}" class="cap{k} clip" data-start="{a}" data-duration="{round(b-a,2)}" data-track-index="0"><div id="cap-{i}-t">{x}</div></div>\n'
    if i>1: j+=f'    tl.fromTo("#cap-{i}-t", {{ scale: 0.82, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.12, ease: "back.out(1.8)" }}, {a});\n'
open(root+'/compositions/captions.html','w').write('''<template>
  <style>
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 140px; width: 800px; bottom: 676px; text-align: center; text-wrap: balance; font: 400 100px/1.06 "Archivo Black", sans-serif; color: #fff; -webkit-text-stroke: 20px #08060f; paint-order: stroke fill; }
    .cap b { font-weight: inherit; color: #ffb347; } .leo, .leo b { color: #7fd8ff; } .big { font-size: 150px; } .big b { color: #ff4a3d; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
'''+h+'  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });\n'+j+'    window.__timelines["captions"] = tl;\n  </script>\n</template>\n')
# atmosphere: vignette, dust, flashes at the big changes, the swap flash
dust=dj=''
for i in range(16):
    x,y,r=random.randint(40,1040),random.randint(200,1800),random.choice([5,6,8]); dust+=f'<i id="dust-{i}" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px"></i>'
    p=random.uniform(4,8); dj+=f'    tl.fromTo("#dust-{i}", {{ x: 0, y: 0, opacity: 0.1 }}, {{ x: {random.randint(-160,160)}, y: {-random.randint(120,360)}, opacity: 0.6, duration: {p:.2f}, repeat: {int(T/p)}, yoyo: true, ease: "sine.inOut" }}, 0);\n'
def flash(id,at,up,hold,down,o=1): return f'    tl.to("{id}", {{ opacity: {o}, duration: {up}, ease: "power2.in" }}, {at-up:.2f});\n    tl.to("{id}", {{ opacity: 0, duration: {down}, ease: "power2.out" }}, {at+hold:.2f});\n'
dj+=flash('#atmos-white',FL,.18,.22,.75)
for n in('watches','cars','staff','dinner'): dj+=flash('#atmos-white',W[n][0],.05,.01,.18,.5)
for n in('press','watch','chef','stop','choice'): dj+=flash('#atmos-black',W[n][0],.08,.01,.2,.9)
for n in('faces','mirror','phone'): dj+=flash('#atmos-red',W[n][0],.04,.01,.25,.85)
dj+=f'    tl.to("#atmos-black", {{ opacity: 1, duration: 0.1 }}, {T-.2:.2f});\n'
ov=''.join(f'<div id="atmos-{c}" class="ov" data-layout-allow-occlusion></div>' for c in('black','red','white'))
open(root+'/compositions/atmos.html','w').write('''<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; } #atmos-vig, .ov { position: absolute; inset: 0; } .ov { opacity: 0; }
    #atmos-vig { background: radial-gradient(ellipse 760px 1150px at 50% 42%, transparent 55%, rgba(3,2,10,.7)), linear-gradient(transparent 50%, rgba(3,2,10,.3) 62%, rgba(3,2,10,.4)); }
    #atmos-black { background: #000; } #atmos-red { background: #ff1d1d; } #atmos-white { background: #fff4d8; }
    #root i { position: absolute; border-radius: 50%; background: #ffd9a0; opacity: 0; }
  </style>
  <div id="root" data-composition-id="atmos" data-width="1080" data-height="1920" data-layout-allow-occlusion>
    <div id="atmos-vig"></div>'''+dust+ov+'\n  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });\n'+dj+'    window.__timelines["atmos"] = tl;\n  </script>\n</template>\n')
# sound effects: (id, file, at, seconds, trim, volume, fade out)
A='audio/%s.wav';M='sfx/%s.mp3'; SC2=lambda n,i:SC[n][i]
L=lambda f:__import__('wave').open(f'{root}/assets/audio/{f}.wav'); dur=lambda f:(lambda w:w.getnframes()/w.getframerate())(L(f))
FX=[('hook-hit',M%'impact-bass-2',0,.3,0,.4,.2),('hook-g',M%'glitch-1',e('hook',0),.45,0,.2,.3),('press',M%'click',ab('press',pr+.41),.3,.05,1.4,0),
('lights',A%'powerdown',ab("swap",e("swap",0)-.05),.5,0,.4,.1),('spin',A%'spin',SC2('swap',0)['start'],dur('spin'),0,.42,0),('crack',A%'crack',ab('swap',e('swap',1)),.65,0,.5,.2),
('whoosh1',A%'bigwhoosh',FL-.5,1.5,0,1.0,.3),('whoosh2',M%'whoosh',FL-.13,.57,0,.6,0),('flash',M%'impact-bass-2',FL,1.0,0,.45,.7),
('engine',A%'engine',SC2('cars',0)['end']+.1,dur('engine'),0,.55,.4),('dinner',A%'dinner',SC2('dinner',0)['start']-.1,dur('dinner'),0,.36,.4),
('ticking',A%'ticking',SC2('watch',0)['start'],dur('ticking'),0,.5,.2),('chef',M%'impact-bass-1',SC2('chef',2)['end']+.05,.5,.03,.3,.4),
('faces',M%'impact-bass-2',W['faces'][0]-.05,.38,0,.4,.3),('faces-g',M%'glitch-1',W['faces'][0]-.1,.42,0,.16,.2),
('door',A%'creak',W['door'][0]-.3,1.1,0,.3,.3),('door-hit',M%'impact-bass-1',SC2('door',1)['end']+.02,.28,.03,.4,.15),
('buzz',A%'buzz',W['phone'][0]+bz,1.1,0,.5,0),('yours',M%'impact-bass-2',SC2('phone',3)['end']+.03,.7,0,.35,.5),
('glass',A%'glass',ab('mirror',bg[-1]),.5,0,.3,.35),('run',M%'whoosh-short',ab('mirror',e('mirror',1)),.57,0,.5,0),
('stay',M%'impact-bass-1',W['end'][0],.4,.03,.45,.3),('back',M%'impact-bass-1',W['end'][0]+b2,.8,.03,.5,.5),('count',A%'countdown',W['end'][0],dur('countdown')-.1,0,.45,.2)]
FX+=[(f'turn{c}',M%'whoosh-short',ab('stop',s('stop',1,c)-.12),.57,0,.08,0) for c in(1,2,3)]
FX+=[(f'bang{i+1}',A%'bang',ab('mirror',x),.7 if i>2 else .38,0,(.6,.65,.7,.8,.85,.95)[i],.25) for i,x in enumerate(bg)]
lanes=[];au=''
for id_,f,a,d,m,v,fo in sorted(FX,key=lambda x:x[2]):
    a=round(a,2);d=round(min(d,T-a),2); ln=next((i for i,x in enumerate(lanes) if x<=a),None)
    if ln is None: ln=len(lanes);lanes.append(0)
    lanes[ln]=a+d; au+=f'      <audio id="sfx-{id_}" src="assets/{f}" data-start="{a}" data-duration="{d}" data-media-start="{m}" data-fade-out="{fo}" data-track-index="{5+ln}" data-volume="{v}"></audio>\n'
host=lambda n,a,d,z,tr,k,x='':f'      <div id="{n}" class="clip" style="z-index: {z}"{x} data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{a}" data-duration="{d}" data-track-index="{tr}" data-track-kind="{k}" data-width="1080" data-height="1920"></div>\n'
hosts=''.join(host(n,*W[n],1,0,'graphics') for n in names)+host('atmos',0,T,2,1,'graphics',' data-layout-allow-occlusion')+host('captions',0,T,3,2,'captions')
open(root+'/index.html','w').write(f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Tomorrow's You: Part 2</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
{hosts}
      <audio id="voices" src="assets/audio/voices.wav" data-start="0" data-duration="{T}" data-track-index="3" data-volume="1.8"></audio>
      <audio id="music" src="assets/audio/music.wav" data-start="0" data-duration="{T}" data-track-index="4" data-volume="1.5"></audio>
{au}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
print(','.join(f'{W[n][0]+x[1]+(.75 if n=="wake" and k==0 else .3 if n!="hook" else .12):.2f}' for n in names for k,x in enumerate(SH[n])))
