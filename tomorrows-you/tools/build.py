# Writes index.html and compositions/ from tools/timing.json. Shot = (image, start, focus x,y in 720x1280 picture space, zoom from->to, screen y of the focus).
import json,re,os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=json.load(open(root+'/tools/timing.json')); T=J['total']
SC={}
for l in J['lines']: SC.setdefault(l['scene'],[]).append(l)
names=list(SC); img=dict(zip(names,'1-app 2-smirk 3-shock 4-coffee 5-spill 6-mansion 7-stare 8-grid 9-choice 1-app'.split()))
st=[0]+[round(SC[n][0]['start']-.12,2) for n in names[1:]]+[round(T,2)]
W={n:(st[i],round(st[i+1]-st[i],2)) for i,n in enumerate(names)}
at=lambda n,i,c:SC[n][i]['caps'][c][1] if SC[n][i]['caps'] else SC[n][i]['start']  # button lines have no caption
s=lambda n,i,c=0:round(max(0,at(n,i,c)-W[n][0]-.1),2)
e=lambda n,i:round(SC[n][i]['end']-W[n][0],2)
X=lambda n,i,c=0:round(s(n,i,c)+W[n][0]+.1,2)
SH={
'app':[(0,400,600,1,1.1,900),(s('app',0,2),415,580,1.35,1.5,620),(s('app',1),450,170,1.6,1.72,640),(s('app',2),405,620,1.6,1.85,760)],
'smirk':[(0,400,500,1,1.07,800),(s('smirk',1),600,640,1.5,1.62,820),(s('smirk',2),400,370,1.42,1.6,680),(s('smirk',3),600,680,1.75,1.9,820)],
'shock':[(0,390,480,1,1.12,720),(s('shock',1),382,435,2.15,2.35,660),(s('shock',2),390,480,1.2,1.3,720),(e('shock',4)+.05,382,435,2.35,2.5,660)],
'coffee':[(0,390,500,1,1.09,800),(s('coffee',1),425,640,1.7,1.85,740),(s('coffee',2),425,620,2.1,2.16,760),(s('coffee',3),390,370,2.1,2.2,660),(s('coffee',4),640,400,2,2.25,680)],
'spill':[(0,600,460,1.9,2.05,680),(s('spill',1),380,600,1,1.06,900),(s('spill',2),265,400,1.9,2.08,660),(s('spill',3),285,680,2.2,2.3,740),(s('spill',3,1),170,1160,1.9,2,900),(s('spill',3,2),360,500,1.02,1.12,760)],
'mansion':[(0,560,130,1.65,1.5,560),(s('mansion',1),380,500,1.12,1,760),(s('mansion',2),430,640,1.8,1.9,760),(s('mansion',2,1),395,340,1.8,1.95,660),(s('mansion',3),380,500,1,1.12,760),(s('mansion',4),395,340,1.3,1.5,640)],
'stare':[(0,380,480,1,1.08,720),(s('stare',1),380,420,1.3,1.38,700),(s('stare',1,1),380,360,1.65,1.75,680),(s('stare',2),380,330,2,2.2,660),(s('stare',3),385,315,2.7,2.95,640),(s('stare',4),380,400,1.5,1.35,680),(s('stare',4,1),380,480,1,1.1,720)],
'grid':[(0,360,230,1.35,1.35,700),(s('grid',1),510,280,2.1,2.2,700),(s('grid',1,1),207,620,2.1,2.2,740),(s('grid',1,2),205,285,2.1,2.2,700),(s('grid',2),360,640,1,1.08,960),(s('grid',3),110,250,2.2,2.32,700),(s('grid',4),360,640,1.12,1.2,960),(s('grid',5),360,800,1.25,1.35,900),(e('grid',5)+.15,517,690,1.95,2.05,760),(e('grid',5)+1.95,530,1068,1.95,2.05,900)],
'choice':[(0,355,520,1,1.08,800),(s('choice',1),160,400,1.85,1.95,660),(s('choice',1,2),345,850,1.85,1.95,760),(s('choice',2),620,620,1.9,2.02,780),(s('choice',2,2),590,330,1.8,1.95,660),(s('choice',3),560,440,1.35,1.5,700),(s('choice',4),590,325,2.4,2.6,640),(e('choice',4)+.15,358,440,2.1,2.3,660)],
'end':[(0,405,620,1.15,1.6,760),(s('end',1),412,580,1.35,1.35,375)]}
def mv(cx,cy,z,ty):
    c=lambda v,lo:round(min(0,max(lo,v)),1)
    return c(540-cx*1.5*z,1080-1080*z),c(ty-cy*1.5*z,1920-1920*z),z
CSS='''    #root { position: absolute; inset: 0; overflow: hidden; background: #07070d; }
    .stage, .mv, .shot { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
    .shot { overflow: hidden; } .mv { transform-origin: 0 0; } .mv img { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
'''
def scene(n,css='',html='',js='',inside=lambda i:'',mvrot=None):
    t0,D=W[n]; h='';j='';S=SH[n]
    for i,(a,cx,cy,z0,z1,ty) in enumerate(S):
        a=0 if i==0 else a; b=S[i+1][0] if i+1<len(S) else D; d=round(b-a,2)
        h+=f'      <div id="{n}-s{i+1}" class="shot clip" data-start="{a}" data-duration="{d}" data-track-index="0"><div id="{n}-m{i+1}" class="mv" data-layout-allow-overflow><img id="{n}-i{i+1}" src="assets/img/{img[n]}.jpg" alt="" />{inside(i)}</div></div>\n'
        x0,y0,_=mv(cx,cy,z0,ty);x1,y1,_=mv(cx,cy,z1,ty)
        if n=='grid' and i==0: y1=mv(cx,1000,z1,960)[1]
        ease='power2.inOut' if n=='grid' and i==0 else 'none'
        j+=f'    tl.fromTo("#{n}-m{i+1}", {{ x: {x0}, y: {y0}, scale: {z0} }}, {{ x: {x1}, y: {y1}, scale: {z1}, duration: {d}, ease: "{ease}" }}, {a});\n'
    open(f'{root}/compositions/{n}.html','w').write(f'<template>\n  <style>\n{CSS}{css}  </style>\n  <div id="root" data-composition-id="{n}" data-width="1080" data-height="1920">\n    <div id="{n}-stage" class="stage" data-layout-allow-overflow>\n{h}    </div>\n{html}  </div>\n  <script>\n    const tl = gsap.timeline({{ paused: true }});\n{j}{js}    window.__timelines["{n}"] = tl;\n  </script>\n</template>\n')
def pulse(id,at,dur,lo,hi,half,ease='sine.inOut'):
    r=max(1,int(dur/half)-1); return f'    tl.fromTo("{id}", {{ opacity: {lo} }}, {{ opacity: {hi}, duration: {half}, repeat: {r}, yoyo: true, ease: "{ease}" }}, {at});\n'
def shake(n,at,amp,k=5):
    v=[amp,-amp*.8,amp*.55,-amp*.3,0][:k]
    return ''.join(f'    tl.to("#{n}-stage", {{ x: {round(a,1)}, y: {round(-a*.5,1)}, duration: 0.045, ease: "none" }}, {round(at+i*.045,3)});\n' for i,a in enumerate(v))
glow=lambda id,c,x,y,r:f'    #{id} {{ position: absolute; inset: 0; opacity: 0; background: radial-gradient(circle {r}px at {x}px {y}px, {c}, transparent); mix-blend-mode: screen; }}\n'
label='<div class="lbl" data-layout-ignore>Tomorrow’s You</div>'
LB='    .lbl { position: absolute; left: 400px; top: 1030px; width: 400px; text-align: center; font: 600 46px Outfit, sans-serif; color: #ffd9a0; rotate: 8.5deg; }\n'
D=lambda n:W[n][1]
scene('app',LB+glow('app-glow','rgba(255,160,60,.30)',620,860,620),'    <div id="app-glow"></div>\n',pulse('#app-glow',0,D('app'),.25,1,1.1),lambda i:label)
scene('smirk',glow('smirk-glow','rgba(255,150,50,.26)',760,900,560),'    <div id="smirk-glow"></div>\n',pulse('#smirk-glow',0,D('smirk'),.1,.9,.9)+f'    tl.fromTo("#smirk-m4", {{ rotation: 0 }}, {{ rotation: -1.2, duration: 0.07, repeat: 1, yoyo: true, ease: "power2.out" }}, {e("smirk",3)});\n')
a=s('shock',2);b=round(e('shock',4)+.05-a,2)
scene('shock',glow('shock-glow','rgba(255,190,90,.24)',560,720,700)+'''    #shock-dim { position: absolute; inset: 0; background: rgba(4,5,16,.72); }
    #shock-vid { position: absolute; left: 230px; top: 300px; width: 620px; height: 730px; }
    #shock-card { position: absolute; inset: 0; border-radius: 44px; overflow: hidden; border: 8px solid #ffb35c; box-shadow: 0 0 90px rgba(255,160,70,.55); background: #000; }
    #shock-clip { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
    #shock-tag { position: absolute; left: 0; right: 0; top: 0; padding: 20px 0 18px; text-align: center; background: rgba(8,6,16,.86); color: #ffd9a0; font: 700 36px "Space Mono", monospace; }
''',f'''    <div id="shock-glow"></div>
    <div id="shock-dim" class="clip" data-start="{a}" data-duration="{b}" data-track-index="1"></div>
    <div id="shock-vid" class="clip" data-start="{a}" data-duration="{b}" data-track-index="2"><div id="shock-card" data-layout-allow-overflow><img id="shock-clip" src="assets/img/5-spill.jpg" alt="" /><div id="shock-tag">TOMORROW 8:14 AM</div></div></div>
''',pulse('#shock-glow',0,D('shock'),.1,1,.35)+f'''    tl.fromTo("#shock-card", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.35, ease: "expo.out" }}, {a});
    tl.fromTo("#shock-clip", {{ x: -130, y: -330, scale: 1, transformOrigin: "0 0" }}, {{ x: -110, y: -300, scale: 1.02, duration: {round(s('shock',4,1)-a,2)}, ease: "none" }}, {a});
    tl.to("#shock-clip", {{ x: -350, y: -1060, scale: 1.4, duration: 0.6, ease: "power3.inOut" }}, {s('shock',4,1)});
''')
scene('coffee',glow('coffee-glow','rgba(255,210,140,.22)',880,420,620),'    <div id="coffee-glow"></div>\n',pulse('#coffee-glow',0,D('coffee'),.3,1,1.6)+shake('coffee',e('coffee',3)-.1,3))
scene('spill',glow('spill-glow','rgba(255,20,20,.42)',620,760,900),'    <div id="spill-glow"></div>\n',pulse('#spill-glow',0,D('spill'),.15,1,.4)+shake('spill',.12,26)+shake('spill',s('spill',2)+.9,14))
scene('mansion',glow('mansion-glow','rgba(255,200,110,.28)',800,300,700),'    <div id="mansion-glow"></div>\n',pulse('#mansion-glow',0,D('mansion'),.2,1,1.3))
scene('stare','    #stare-dark { position: absolute; inset: 0; background: radial-gradient(circle 760px at 540px 660px, transparent 35%, rgba(3,2,10,.88)); opacity: 0; }\n','    <div id="stare-dark"></div>\n',f'    tl.fromTo("#stare-dark", {{ opacity: 0.1 }}, {{ opacity: 1, duration: {round(s("stare",4)-1,2)}, ease: "power1.in" }}, 1);\n'+shake('stare',s('stare',3)+1.2,4))
kn=[round(e('grid',4)+x,2) for x in(.2,.55,.9)]
S1=e('grid',5)+.35;S2=e('grid',5)+2.15
sg=lambda i:('<div class="sg" id="grid-t1" style="left:601px;top:935px;width:350px;height:190px;rotate:-5.1deg" data-layout-ignore>DON’T<br>SWAP</div>' if i==8 else '<div class="sg" id="grid-t2" style="left:628px;top:1505px;width:320px;height:190px;rotate:-4.2deg;font-size:70px" data-layout-ignore>LET US<br>OUT</div><div class="sg" id="grid-t1b" style="left:601px;top:935px;width:350px;height:190px;rotate:-5.1deg" data-layout-ignore>DON’T<br>SWAP</div>' if i==9 else '')
scene('grid','''    @font-face { font-family: "Marker"; src: url("assets/fonts/permanent-marker-latin-400-normal.woff2") format("woff2"); }
    .sg { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font: 400 82px/0.98 Marker, sans-serif; color: #a3131a; }
    #grid-glow { position: absolute; inset: 0; opacity: 0; box-shadow: inset 0 0 220px rgba(255,20,30,.75); }
''','    <div id="grid-glow"></div>\n',pulse('#grid-glow',0,D('grid'),.2,1,.8)+''.join(shake('grid',k,22) for k in kn)+f'''    tl.fromTo("#grid-t1", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {S1:.2f});
    tl.fromTo("#grid-t2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {S2:.2f});
''',sg)
scene('choice',glow('choice-blue','rgba(70,150,255,.34)',120,800,620)+glow('choice-gold','rgba(255,190,60,.34)',960,800,620),'    <div id="choice-blue"></div>\n    <div id="choice-gold"></div>\n',pulse('#choice-blue',0,s('choice',2),.2,1,1)+f'    tl.to("#choice-blue", {{ opacity: 0, duration: 0.3 }}, {s("choice",2)});\n'+pulse('#choice-gold',s('choice',2),D('choice')-s('choice',2),.2,1,1))
q1=s('end',1);dE=round(D('end')-q1,2)
scene('end',LB+'''    #end-dim { position: absolute; inset: 0; background: linear-gradient(rgba(5,5,14,.05), rgba(5,5,14,.12) 29%, rgba(5,5,14,.82) 36%, rgba(5,5,14,.92)); }
    .btn { position: absolute; left: 180px; width: 720px; height: 168px; }
    .btn div { width: 100%; height: 100%; border-radius: 84px; display: flex; align-items: center; justify-content: center; font: 400 92px "Archivo Black", sans-serif; letter-spacing: .04em; }
    #end-swap { top: 650px; } #end-swap-in { background: #ffbe4d; color: #1a0f00; box-shadow: 0 0 80px rgba(255,180,60,.6); }
    #end-del { top: 842px; } #end-del-in { background: #c4161f; color: #fff; box-shadow: 0 0 80px rgba(220,20,30,.6); }
    #end-bar { position: absolute; left: 180px; top: 1032px; width: 720px; height: 12px; } #end-bar-bg { position: absolute; inset: 0; border-radius: 7px; background: rgba(255,255,255,.18); overflow: hidden; } #end-bar-in { width: 100%; height: 100%; background: #fff; transform-origin: 0 50%; }
''',f'''    <div id="end-dim" class="clip" data-start="{q1}" data-duration="{dE}" data-track-index="1"></div>
    <div id="end-swap" class="btn clip" data-start="{q1}" data-duration="{dE}" data-track-index="2"><div id="end-swap-in">SWAP</div></div>
    <div id="end-del" class="btn clip" data-start="{s('end',2)}" data-duration="{round(D('end')-s('end',2),2)}" data-track-index="3"><div id="end-del-in">DELETE</div></div>
    <div id="end-bar" class="clip" data-start="{s('end',3)}" data-duration="{round(D('end')-s('end',3),2)}" data-track-index="4"><div id="end-bar-bg"><div id="end-bar-in"></div></div></div>
''',f'''    tl.fromTo("#end-swap-in", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(1.5)" }}, {q1});
    tl.fromTo("#end-del-in", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(1.5)" }}, {s('end',2)});
    tl.fromTo("#end-bar-in", {{ scaleX: 1 }}, {{ scaleX: 0, duration: {round(D('end')-s('end',3)-.6,2)}, ease: "none" }}, {s('end',3)});
    tl.to("#end-swap-in", {{ scale: 1.05, duration: 0.45, repeat: {int((D('end')-s('end',3))/.45)-1}, yoyo: true, ease: "sine.inOut" }}, {s('end',3)});
    tl.to("#end-del-in", {{ scale: 1.05, duration: 0.45, repeat: {int((D('end')-s('end',3)-.45)/.45)-1}, yoyo: true, ease: "sine.inOut" }}, {round(s('end',3)+.45,2)});
''',lambda i:label if i==0 else '')
# captions
C=[c for l in J['lines'] for c in l['caps']]; h=j=''
for i,(x,a,b) in enumerate(C,1):
    a=0 if i==1 else round(a-.04,2); nx=round(C[i][1]-.04,2) if i<len(C) else round(T,2); b=min(nx,round(b+.35,2))
    if i==len(C): b=round(T,2)
    big=' big' if re.fullmatch(r'\*8:1\d\*',x) else ''
    x=re.sub(r'\*(.+?)\*',r'<b>\1</b>',x).replace("'",'’')
    h+=f'    <div id="cap-{i}" class="cap{big} clip" data-start="{a}" data-duration="{round(b-a,2)}" data-track-index="0"><div id="cap-{i}-t">{x}</div></div>\n'
    if i>1: j+=f'    tl.fromTo("#cap-{i}-t", {{ scale: 0.88, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.14, ease: "power3.out" }}, {a});\n'
open(root+'/compositions/captions.html','w').write('''<template>
  <style>
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 140px; width: 800px; bottom: 676px; text-align: center; text-wrap: balance; font: 400 100px/1.06 "Archivo Black", sans-serif; color: #fff; -webkit-text-stroke: 20px #08060f; paint-order: stroke fill; }
    .cap b { font-weight: inherit; color: #ffb347; } .big { font-size: 190px; } .big b { color: #ff4a3d; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
'''+h+'  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });\n'+j+'    window.__timelines["captions"] = tl;\n  </script>\n</template>\n')
# atmosphere: vignette, dips at scene changes, drifting dust
import random; random.seed(4); dust=dj=''
for i in range(16):
    x,y,r=random.randint(40,1040),random.randint(200,1800),random.choice([5,6,8]); dust+=f'<i id="dust-{i}" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px"></i>'
    p=random.uniform(7,13); n=int(T/p); dj+=f'    tl.fromTo("#dust-{i}", {{ x: 0, y: 0, opacity: 0.1 }}, {{ x: {random.randint(-120,120)}, y: {-random.randint(100,320)}, opacity: 0.55, duration: {p:.2f}, repeat: {n}, yoyo: true, ease: "sine.inOut" }}, 0);\n'
for n in names[1:]:
    c=W[n][0]; f='#atmos-red' if n=='spill' else '#atmos-black'
    dj+=f'    tl.to("{f}", {{ opacity: 0.95, duration: {0.05 if n=="spill" else 0.2}, ease: "power2.in" }}, {round(c-(0.05 if n=="spill" else 0.2),2)});\n    tl.to("{f}", {{ opacity: 0, duration: 0.4, ease: "power2.out" }}, {c+.02:.2f});\n'
dj+=f'    tl.to("#atmos-black", {{ opacity: 1, duration: 0.12 }}, {T-.2:.2f});\n'
open(root+'/compositions/atmos.html','w').write('''<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; }
    #atmos-vig, #atmos-black, #atmos-red { position: absolute; inset: 0; }
    #atmos-vig { background: radial-gradient(ellipse 760px 1150px at 50% 42%, transparent 55%, rgba(3,2,10,.7)), linear-gradient(transparent 50%, rgba(3,2,10,.3) 62%, rgba(3,2,10,.4)); }
    #atmos-black { background: #000; opacity: 0; } #atmos-red { background: #ff1d1d; opacity: 0; }
    #root i { position: absolute; border-radius: 50%; background: #ffd9a0; opacity: 0; }
  </style>
  <div id="root" data-composition-id="atmos" data-width="1080" data-height="1920" data-layout-allow-occlusion>
    <div id="atmos-vig"></div>'''+dust+'<div id="atmos-black" data-layout-allow-occlusion></div><div id="atmos-red" data-layout-allow-occlusion></div>\n  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });\n'+dj+'    window.__timelines["atmos"] = tl;\n  </script>\n</template>\n')
# sound: (id, file, at, dur, trim, volume, fade)
FX=[('ping','notification',.05,2,0,.35,.6),('tap','click',W['smirk'][0]+e('smirk',3),.3,.05,.8,0),('vid','glitch-3',X('shock',2),1.2,0,.2,.6),('riser','riser',W['spill'][0]-3.6,3.55,.6,.12,.1),('hit','impact-bass-2',W['spill'][0],.4,0,.36,.32),('cup','impact-bass-1',X('spill',2)+.9,.9,.03,.2,.5),('eyes','glitch-3',X('stare',3)+1.2,1,0,.14,.5),('scroll','whoosh',W['grid'][0]+.5,.57,0,.16,0)]
FX+=[(f'knock{i+1}','impact-bass-1',W['grid'][0]+k-.01,.32,.03,v,.2) for i,(k,v) in enumerate(zip(kn,(.5,.45,.55)))]
FX+=[('sign1','glitch-1',W['grid'][0]+S1,1,0,.15,.5),('sign2','glitch-1',W['grid'][0]+S2,1,0,.18,.5),('swap','impact-bass-1',X('end',1)-.1,.7,.03,.22,.4),('del','impact-bass-1',X('end',2)-.1,.7,.03,.22,.4)]
au=''.join(f'      <audio id="sfx-{i}" src="assets/sfx/{f}.mp3" data-start="{a:.2f}" data-duration="{d}" data-media-start="{m}" data-fade-out="{fo}" data-track-index="{4 if i not in("cup","sign2") else 5}" data-volume="{v}"></audio>\n' for i,f,a,d,m,v,fo in FX)
hosts=''.join(f'      <div id="{n}" class="clip" style="z-index: 1" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{W[n][0]}" data-duration="{W[n][1]}" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920"></div>\n' for n in names)
hosts+=''.join(f'      <div id="{n}" class="clip" style="z-index: {z}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="0" data-duration="{T}" data-track-index="{z-1}" data-track-kind="{k}" data-width="1080" data-height="1920"></div>\n' for n,z,k in(('atmos',2,'graphics'),('captions',3,'captions')))
hosts=hosts.replace('id="atmos" class="clip"','id="atmos" class="clip" data-layout-allow-occlusion')
open(root+'/index.html','w').write(f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Tomorrow's You</title>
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
      <audio id="narration" src="assets/audio/narration.wav" data-start="0" data-duration="{T}" data-track-index="6" data-volume="1.8"></audio>
      <audio id="music" src="assets/audio/suspense.wav" data-start="0" data-duration="{T}" data-track-index="7" data-volume="0.25"></audio>
{au}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
# review times: just after each shot starts
print(','.join(f'{W[n][0]+a+min(.6,.5):.2f}' for n in names for (a,*_) in SH[n]))
