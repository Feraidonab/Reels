# Original music and sound effects, timed to tools/timing.json. Seeded, repeatable. Music and beds are ducked under the voices.
import json,sys,numpy as np,soundfile as sf
root=sys.argv[1]; J=json.load(open(root+'/tools/timing.json')); sr=32000; T=J['total']; N=int((T+.3)*sr); t=np.arange(N)/sr; rng=np.random.default_rng(11)
SC={}
for l in J['lines']: SC.setdefault(l['scene'],[]).append(l)
st=lambda s,i=0:SC[s][i]['start']; en=lambda s,i=-1:SC[s][i]['end']; tau=2*np.pi
def save(n,x,peak=.8): x=np.asarray(x); x=x/abs(x).max()*peak; sf.write(f'{root}/assets/audio/{n}.wav',x.T if x.ndim>1 else x,sr,subtype='PCM_16')
def add(X,at,s,g=1.):
    i=int(at*sr); n=min(len(s),len(X)-i)
    if n>0 and i>=0: X[i:i+n]+=g*s[:n]
def lp(x,fc): F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(F/(1+(f/fc)**4),len(x))
def hp(x,fc): F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(F*(f/fc)**4/(1+(f/fc)**4),len(x))
def room(x,d,w):
    n=int(d*sr); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/sr*6/d); ir/=np.sqrt((ir**2).sum()); L=len(x)+n
    return x+w*np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)[:len(x)]
noise=lambda d:rng.standard_normal(int(d*sr)); ax=lambda d:np.arange(int(d*sr))/sr
midi=lambda m:440*2**((m-69)/12)
# ducking follows the lines themselves: down just before a voice starts, back up in the pauses left for sounds
on=np.zeros(N)
for l in J['lines']:
    if l['who']!='-': on=np.maximum(on,np.interp(t,[l['start']-.18,l['start']-.03,l['end'],l['end']+.3],[0,1,1,0]))
hush=np.interp(t,[0,st('swap',4)-.12,st('swap',4)-.02,en('swap',4)-.15,en('swap',4)+.1,T+1],[1,1,.1,.1,1,1])  # near silence for the whisper
duck=lambda depth:(1-depth*on)*hush
def kick(): u=ax(.22); return np.sin(tau*(48*u+5.5*(1-np.exp(-u*32))))*np.exp(-u*15)
def clap(): u=ax(.16); x=hp(noise(.16),900); return x*(np.exp(-u*30)+.7*np.exp(-abs(u-.012)*300))*.35
def hat(): u=ax(.05); return hp(noise(.05),6000)*np.exp(-u*90)*.3
def pluck(f,d=.5): u=ax(d); return (np.sin(tau*f*u)+.5*np.sin(tau*2*f*u)*np.exp(-u*9)+.25*np.sin(tau*4*f*u)*np.exp(-u*20))*np.exp(-u*7)*np.minimum(1,u/.003)
# ---- happy music: 124 bpm, C G Am F ----
B=60/124; h0=st('wake')-.45; h1=en('stop',0)-.05; H=np.zeros((2,N)); K=[(48,(64,67,72,76)),(43,(62,67,71,74)),(45,(64,69,72,76)),(41,(65,69,72,77))]
mel=[76,None,79,76,84,None,83,79,74,None,79,74,83,None,79,74,72,None,76,81,84,None,81,76,77,None,81,84,79,77,76,74]
b=0
while h0+b*B/2<h1:
    at=h0+b*B/2; bar=(b//8)%4; r,c=K[bar]; s=b%8
    if s%2==0: add(H[0],at,kick(),.75); add(H[1],at,kick(),.75)
    if s in(2,6): add(H[0],at,clap(),.8); add(H[1],at,clap(),.8)
    add(H[b%2],at,hat(),.6)
    if s in(0,3,6): x=pluck(midi(r),.45); add(H[0],at,x,.5); add(H[1],at,x,.5)
    if s%2==1:
        for j,m in enumerate(c): add(H[j%2],at,pluck(midi(m),.35),.16)
    m=mel[b%32]
    if m: add(H[0],at,pluck(midi(m),.6),.24); add(H[1],at+.012,pluck(midi(m),.6),.24)
    b+=1
# gold strings during dinner
for i in range(int((st('watch')-st('dinner'))/(4*B))+1):
    at=st('dinner')-.1+i*4*B; r,c=K[i%4]; u=ax(4*B+.3); ev=np.minimum(1,u/.15)*np.minimum(1,(u[-1]-u)/.3)
    for j,m in enumerate(c): 
        f=midi(m); vib=.004*np.sin(tau*5.6*u+j); ph=tau*np.cumsum(f*(1+vib))/sr; x=sum(np.sin(ph*q)/q**1.3 for q in range(1,7))*ev; add(H[j%2],at,x,.07); add(H[1-j%2],at,x,.03)
H=np.array([room(x,.8,.18) for x in H])
# goes sour at the watch, then tape-stops: read position slows down
rate=np.ones(N); a,z=st('watch',1),en('stop',0)-.55; m=t>a; rate[m]=1-.035*np.clip((t[m]-a)/(z-a),0,1)+.03*np.sin(tau*1.1*(t[m]-a))*np.clip((t[m]-a)/3,0,1); m=t>z; rate[m]=np.clip(1-(t[m]-z)/.6,0,1)
pos=np.cumsum(rate); H=np.array([np.interp(pos,np.arange(N),x) for x in H]); 
lev=np.interp(t,[0,h0,h0+.1,st('dinner'),st('watch'),st('watch',1),z,z+.55,z+.6,T+1],[0,0,1,1.05,.9,.55,.5,.5,0,0]); H*=lev
# ---- suspense ----
U=np.zeros((2,N))
def drone(a,b,f,g):
    m=(t>=a)&(t<b); u=t[m]-a; ev=np.minimum(1,u/.5)*np.minimum(1,(b-a-u)/.15)
    for c,d in((0,-.2),(1,.25)): U[c][m]+=g*ev*sum(np.sin(tau*(f*q+d)*u+.5*np.sin(.7*u+q))/q for q in(1,2,3,4,6))
def pulse(a,b,bpm,root_,g):
    s=30/bpm; i=0
    while a+i*s<b:
        k=[0,0,1,0,0,3,0,1][i%8]; u=ax(s*1.3); f=midi(root_+k); x=np.tanh(2.2*sum(np.sin(tau*f*q*u)/q for q in range(1,9)))*np.exp(-u*9)
        gg=g*(.7+.5*min(1,i*s/max(1,b-a))); add(U[0],a+i*s,x,gg); add(U[1],a+i*s+.006,x,gg)
        if i%4==0: add(U[0],a+i*s,kick(),gg*2.2); add(U[1],a+i*s,kick(),gg*2.2)
        i+=1
def trem(a,b,ms,g):
    m=(t>=a)&(t<b); u=t[m]-a; r=(u/(b-a))
    for j,n_ in enumerate(ms): f=midi(n_)*(1+.03*r); ph=tau*np.cumsum(f)/sr; U[j%2][m]+=g*(.25+.75*r**1.5)*(.6+.4*np.sin(tau*11*u))*sum(np.sin(ph*q+j)/q for q in range(1,6))
fl=en('swap',4)+.75
drone(0,st('press'),55,.35); trem(0,st('press'),(69,70),.06)
drone(st('press'),fl,55,.2); pulse(st('press'),fl,140,33,.17); trem(st('swap',1),fl,(69,72,75,76),.07)
drone(st('watch',1),z,49,.13); trem(st('watch',2),z,(68,69),.035)
drone(st('stop',1)-.3,st('faces')-.1,49,.25); trem(st('stop',1),st('faces')-.1,(68,69,75),.08)
drone(st('faces'),st('phone'),55,.2); pulse(st('faces')+.1,st('phone')-.1,150,33,.19); trem(st('mirror'),st('door',2),(69,70,76,77),.075); trem(st('door',2),st('phone')-.1,(72,73,79),.08)
drone(st('phone'),T-.35,46,.24); pulse(st('choice'),T-1.0,112,30,.15); trem(st('choice'),en('choice'),(66,67,73),.07); trem(st('end'),T-1.0,(69,70,76,82),.08)
U=np.array([room(hp(x,60),1.4,.3) for x in U]); U*=np.minimum(1,np.maximum(0,(T-.3-t)/.25))
H/=abs(H).max(); U/=abs(U).max()
save('music',np.array([(H[c]*.55*duck(.74)+U[c]*.62*duck(.72)) for c in(0,1)]),.7)
# ---- effects ----
def dip(x,at,depth):  # lower an effect while someone is talking
    x=np.asarray(x); i=int(at*sr); g=np.ones(x.shape[-1]); q=duck(depth)[i:i+len(g)]; g[:len(q)]=q; return x*g
def engine(d,pts):
    u=ax(d); r=np.interp(u,*zip(*pts)); ph=tau*np.cumsum(r)/sr; x=sum(np.sin(ph*q*.5+q*q)*a for q,a in((1,.5),(2,1),(3,.55),(4,.8),(5,.4),(6,.5),(8,.35),(11,.2)))
    th=np.clip(np.gradient(r)*sr/250,0,1); th=np.convolve(th,np.ones(1600)/1600,'same'); y=np.tanh(x*(1.1+1.5*th))+.35*lp(noise(d)[:len(u)],1800)*(.4+th)*(1+.6*np.sin(ph*.5))
    return hp(y,70)*(.35+.65*np.clip(r/220,0,1))*np.minimum(1,u/.06)*np.minimum(1,(d-u)/.35)
d=st('staff')-en('cars')-.2
save('engine',dip(np.array([engine(d,[(0,80),(.22,210),(.42,100),(.65,270),(.85,140),(1.05,330),(d-.3,360),(d,160)]),engine(d,[(0,60),(.3,90),(.5,180),(.7,95),(1.0,260),(d,90)])]),en('cars')+.1,.9),.8)
def tick(f=2600): u=ax(.06); return (np.sin(tau*f*u)*.5+np.sin(tau*f*1.63*u)*.4+hp(noise(.06),2500)*.5)*np.exp(-u*110)
d=st('chef')-st('watch')+.2; x=np.zeros(int(d*sr)); a=0; i=0
while a<d-.1: q=tick(2600 if i%2 else 2000); q=np.concatenate([q[::-1]*.55,q]) if a+st('watch')>st('watch',1)-.2 else q; add(x,a,q); a+=.5 if a+st('watch')<st('watch',1) else .42; i+=1
save('ticking',dip(room(x,.3,.25),st('watch'),.86),.8)
d=T-st('end'); x=np.zeros(int(d*sr)); a=0.
while a<d-.9: add(x,a,tick(2300)); a+=max(.16,.5-.1*a)
save('countdown',room(x,.4,.3),.7)
# dinner: glasses, cutlery over the chatter
c,cs=sf.read(root+'/assets/audio/crowd.wav'); d=st('watch',0)-st('dinner')+.5; u=ax(d); x=np.interp(u%(len(c)/cs-.1),np.arange(len(c))/cs,c)*3.2
def clink(f,k=7): u=ax(.7); return sum(np.sin(tau*f*q*u)*np.exp(-u*k*(1+.5*j))/(1+j) for j,q in enumerate((1,2.32,3.87,5.1)))
for b in(en('dinner',0),en('dinner',1)):  # glasses touch in the pauses
    for a,f,g in((.12,2350,.8),(.18,2790,.7),(.5,3300,.25),(.62,2500,.4)): add(x,b-st('dinner')+.1+a,clink(f),g)
save('dinner',dip(x*np.minimum(1,u/.25)*np.minimum(1,(d-u)/.5),st('dinner')-.1,.93),.8)
def bang(g=1): u=ax(.7); x=np.sin(tau*(95*u-40*u*u))*np.exp(-u*13)+.7*lp(noise(.7),700)*np.exp(-u*28)+sum(np.sin(tau*f*u+f)*np.exp(-u*9) for f in(1130,1720,2480,3910))*.09+hp(noise(.7),3500)*np.exp(-u*24)*.16; return g*np.tanh(1.6*x)
save('bang',room(bang(),.4,.25),.9)
u=ax(1.1); x=np.zeros(len(u))
for _ in range(38): a=rng.uniform(0,.35)**1.3; add(x,a,clink(rng.uniform(2400,6500),16),rng.uniform(.1,.6))
x+=hp(noise(1.1),3000)*np.exp(-u*16)*1.2; save('glass',x,.8)
x=np.zeros(int(1.1*sr))
for a in(0,.6): u=ax(.42); q=np.tanh(3*np.sin(tau*158*u))*(.75+.25*np.sin(tau*27*u))+.25*hp(noise(.42),1500)*(np.sin(tau*79*u)>.3); add(x,a,q*np.minimum(1,u/.015)*np.minimum(1,(.42-u)/.03))
save('buzz',hp(x,110),.8)
# the swap: a spinning rush that speeds up, plus rumble
d=fl-st('swap',0); u=ax(d); r=u/d; n=noise(d)[:len(u)]; sp=.5+.5*np.sin(tau*np.cumsum(.8+7*r**2)/sr); band=lp(n,900)*(1-r)+hp(lp(n,4200),500)*r
save('spin',dip(np.array([band*(.15+.85*r**1.6)*(.3+.7*sp)+.8*lp(n,90)*(.4+r),band*(.15+.85*r**1.6)*(1-.7*sp)+.8*lp(n,90)*(.4+r)])*np.minimum(1,u/.2),st('swap',0),.85),.85)
d=1.5; u=ax(d); n=noise(d); g=np.exp(-((u-.5)/.17)**2)+.5*np.exp(-np.maximum(0,u-.5)*4)*(u>.5); fsw=np.exp(-((u-.5)/.3)**2)
save('bigwhoosh',(lp(n,500)*(1-fsw)+hp(lp(n,6000),300)*fsw*1.3)*g+1.2*np.sin(tau*(60*u-14*u*u))*np.exp(-np.maximum(0,u-.5)*3.5)*(u>.5),.95)
u=ax(.9); save('crack',np.tanh(3*lp(noise(.9),1600)*np.exp(-u*9)*(1+2*(rng.random(len(u))>.996)))+np.sin(tau*(70*u-30*u*u))*np.exp(-u*6),.9)
u=ax(.5); save('powerdown',sum(np.sin(tau*np.cumsum(f*np.exp(-u*5))/sr) for f in(420,630,210))*np.exp(-u*4),.6)
u=ax(1.6); save('creak',np.tanh(2*sum(np.sin(tau*np.cumsum((150+90*np.sin(2.1*u+.4)+14*np.sin(tau*17*u))*q)/sr)/q for q in(1,2,3,5)))*np.exp(-((u-.6)/.45)**2)*.6,.6)
print('ok %.1f'%T,'flash %.2f'%fl)
