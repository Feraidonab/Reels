# Original suspense bed, timed to the scenes: drone, minor pad, sparse piano, clock ticks, heartbeat. Seeded, repeatable.
import json,sys,numpy as np,soundfile as sf
root=sys.argv[1]; J=json.load(open(root+'/tools/timing.json')); sr=32000; N=int((J['total']+.5)*sr); t=np.arange(N)/sr
rng=np.random.default_rng(7); S={}
for l in J['lines']: S.setdefault(l['scene'],l['start'])
line=lambda s,i:[l for l in J['lines'] if l['scene']==s][i]
def env(p): x,y=zip(*p); return np.interp(t,x,y)
L=np.zeros(N);R=np.zeros(N)
# drone, slow beating between ears
for f,a in((55,.30),(110,.22),(164.8,.09),(220,.05)):
    L+=a*np.sin(2*np.pi*(f-.11)*t+.4*np.sin(.23*t)); R+=a*np.sin(2*np.pi*(f+.13)*t+.4*np.sin(.19*t+1))
# pad: Am, F, Dm, E(b9) every 8 s
ch=[(220,261.6,329.6),(174.6,220,261.6),(146.8,220,349.2),(164.8,207.7,349.2)]
for i in range(int(t[-1]//8)+1):
    e=np.clip(1-abs(t-(i*8+4.5))/5.5,0,1)**1.3
    m=e>0
    for j,f in enumerate(ch[i%4]):
        for d,(X) in((-.25,L),(.3,R)):
            X[m]+=.055*e[m]*(np.sin(2*np.pi*(f+d)*t[m])+.35*np.sin(4*np.pi*(f+d)*t[m]+j)+.12*np.sin(6*np.pi*(f+d)*t[m]))
wet=np.zeros((2,N))
def add(X,at,s,g):
    i=int(at*sr); n=min(len(s),N-i)
    if n>0 and i>=0: X[i:i+n]+=g*s[:n]
u=np.arange(int(3.2*sr))/sr
note=lambda f:sum(a*np.sin(2*np.pi*f*h*u*(1+.0004*h*h))*np.exp(-u*(1.1+.7*h)) for h,a in((1,1),(2,.45),(3,.2),(4,.1)))*np.minimum(1,u/.006)
seq=[659.3,0,622.3,0,659.3,523.3,0,493.9,0,440,0,415.3]
for i in range(int(t[-1]/4)):
    f=seq[i%len(seq)]
    if f: g=.07*(.8+.4*rng.random()); add(wet[i%2],i*4+2,note(f),g); add(wet[1-i%2],i*4+2,note(f),g*.5)
# clock ticks once a second: careful morning, stare, choice to the end
v=np.arange(int(.05*sr))/sr
tk=lambda f:(np.sin(2*np.pi*f*v)*.6+rng.standard_normal(len(v))*.4)*np.exp(-v*140)
for a,b,g in((S['coffee'],S['spill']-.4,.16),(line('stare',2)['start'],S['grid']-.3,.12),(S['choice'],J['total']-.6,.15)):
    x=a
    while x<b: add(wet[0],x,tk(2100),g); add(wet[1],x+.5,tk(1700),g*.8); x+=1
# heartbeat
h=np.arange(int(.28*sr))/sr; hb=np.sin(2*np.pi*(70*h-60*h*h))*np.exp(-h*13); hb=hb+.4*np.tanh(3*hb)*np.exp(-h*20)
for a,b,g,p in((line('shock',1)['start'],S['coffee']-.5,.45,1.1),(S['spill'],S['mansion']-.6,.55,.8),(line('grid',2)['start'],line('grid',4)['start'],.4,1.05),(line('choice',3)['start'],J['total']-2.2,.5,.9)):
    x=a
    while x<b:
        for o,k in((0,1),(.24,.65)): add(L,x+o,hb,g*k); add(R,x+o,hb,g*k)
        x+=p
# rising tension tone into the spill and the final question
def rise(end,d,g):
    i=int((end-d)*sr); n=int(d*sr); q=np.arange(n)/n; f=220*2**(q*1.0); ph=2*np.pi*np.cumsum(f)/sr
    s=(np.sin(ph)+np.sin(ph*1.059))*q**2*g; L[i:i+n]+=s; R[i:i+n]+=s*.9
rise(S['spill'],6,.11); rise(line('choice',4)['start'],6,.08)
# room: exponentially decaying noise
ir=rng.standard_normal((2,int(2.6*sr)))*np.exp(-np.arange(int(2.6*sr))/sr*2.4); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
nf=1<<int(np.ceil(np.log2(N+ir.shape[1])))
out=[]
for d,X,w,r in((0,L,wet[0],ir[0]),(1,R,wet[1],ir[1])):
    z=X*.35+w; F=np.fft.rfft(z,nf)*np.fft.rfft(r,nf); out.append(X+w*.7+.45*np.fft.irfft(F,nf)[:N])
o=np.array(out)
k=line('grid',4); dead=k['end']   # near silence for the knocks and the signs
g=env([(0,.55),(1.5,.8),(S['shock'],.8),(S['coffee'],.7),(S['spill']-.5,1.15),(S['spill']-.15,.25),(S['spill']+.3,1.1),(S['mansion'],.7),(line('stare',2)['start'],.75),(line('stare',4)['start'],1.05),(S['grid'],.8),(dead-.2,.9),(dead,.12),(dead+1.5,.12),(line('grid',5)['end'],.3),(line('grid',5)['end']+1.6,1.0),(S['choice'],.85),(line('choice',4)['start'],1.15),(line('choice',4)['end']+.3,.4),(S['end'],.8),(line('end',2)['start'],1),(J['total']-1.6,1),(J['total']-.5,0),(J['total']+1,0)])
o*=g*np.minimum(1,t/1.0); o*=.6/abs(o).max()
sf.write(root+'/assets/audio/suspense.wav',o.T,sr,subtype='PCM_16'); print('music %.1fs'%(N/sr))
