# Voices (Kokoro, local). N storyteller, L Leo, S staff, A staff with Leo's face, C chef, P phone. Writes voices.wav, crowd.wav, timing.json.
import json,sys,subprocess,numpy as np,soundfile as sf,os,tempfile
from kokoro_onnx import Kokoro
m,root=sys.argv[1:3]; k=Kokoro(m+'/kokoro-v1.0.onnx',m+'/voices-v1.0.bin'); S=json.load(open(root+'/tools/script.json')); sr=24000
tmp=tempfile.mkdtemp()
def trim(a): e=np.where(abs(a)>.01)[0]; return a[max(0,e[0]-200):e[-1]+1300]
def fx(a,f):
    sf.write(tmp+'/a.wav',a,sr); subprocess.run(['ffmpeg','-v','error','-y','-i',tmp+'/a.wav','-af',f,'-ar',str(sr),tmp+'/b.wav'],check=True); return sf.read(tmp+'/b.wav')[0]
def tts(t,v,s): return trim(k.create(t,voice=v,speed=s,lang='en-gb' if v[0]=='b' else 'en-us')[0])
def mix(L,off,g=None):
    n=max(len(a)+int(o*sr) for a,o in zip(L,off)); o=np.zeros(n)
    for a,x in zip(L,off): i=int(x*sr); o[i:i+len(a)]+=a
    return o
lvl=lambda a,t:a*(t/np.sqrt(np.mean(np.sort(a*a)[len(a)//2:])))
def say(w,t,s,q):
    if w=='N': a,_=k.create(t,voice='am_michael',speed=s,lang='en-us'); z=np.where(abs(a)>.01)[0]; return lvl(a[max(0,z[0]-240):z[-1]+1600],.12)  # identical to Part 1
    if w=='L': return lvl(fx(tts(t,'am_puck',s),'rubberband=pitch=1.2:formant=shifted,highpass=f=110,treble=g=2:f=3500'),.13)
    if w=='P': a=tts(t,'af_nicole',s); return fx(lvl(a,.3 if len(t)<8 else .2),'treble=g=4:f=3000,aecho=0.9:0.7:70|140:0.3|0.2')
    if w=='C': return lvl(fx(tts(t,'bm_lewis',s),'rubberband=pitch=0.94'),.12)
    if w=='S':  # one line in true unison: every voice stretched to the lead's length
        b=tts(t,'bm_george',s); R=[lvl(b,.1)]
        for v in('bf_emma','am_michael','bf_isabella'): q=tts(t,v,s); R.append(lvl(fx(q,f'rubberband=tempo={len(q)/len(b):.4f}')[:len(b)],.045))
        return lvl(mix(R,(0,.004,.008,.012)),.12)
    if w=='A':
        b=tts(t,'am_puck',s); return lvl(mix([fx(b,f'rubberband=pitch={p}') for p in(1.2,1.14,.8,1.02,.62)],(0,.004,.008,.012,.006)),.13)
t=.25; out=np.zeros(int(130*sr)); T=[]; n=sum(len(l) for _,l in S); i=0
for sc,ls in S:
    for w,txt,cap,sp,gap in ls:
        if w=='-': t+=gap; T.append(dict(scene=sc,who=w,start=round(t-gap,3),end=round(t,3),caps=[])); continue
        a=say(w,txt,sp,i/n); i+=1; d=len(a)/sr; j=int(t*sr); out[j:j+len(a)]+=a
        c=cap.split('|'); wt=[max(3,len(k.tokenizer.phonemize(''.join(ch for ch in x if ch.isalnum() or ch in " '").lower(),'en-us'))) for x in c]; q=np.cumsum([0]+wt)/sum(wt)
        T.append(dict(scene=sc,who=w,start=round(t,3),end=round(t+d,3),caps=[[x,round(t+d*q[z],3),round(t+d*q[z+1],3)] for z,x in enumerate(c)])); t+=d+gap
o=out[:int(t*sr)]; o=np.tanh(o*1.2)/1.2; sf.write(root+'/assets/audio/voices.wav',o,sr,subtype='PCM_16')
json.dump(dict(total=round(t,2),lines=T),open(root+'/tools/timing.json','w'),indent=1)
# dinner-party chatter: many people talking over each other
C=[('af_bella',"Oh, absolutely, the lobster is divine tonight, you simply must try it."),('bm_george',"And so I told him, buy the whole island, why not?"),('bf_emma',"Darling, what a wonderful party, the music is lovely."),('am_michael',"Another glass? Yes, please, just a little more."),('af_sarah',"Ha ha ha! No, he did not say that!"),('bm_fable',"To your health, everyone, cheers, cheers!"),('am_eric',"We were in Monaco last week, the weather was perfect."),('bf_isabella',"Ha ha! Oh, stop it, you are too funny.")]
o=np.zeros(8*sr); rng=np.random.default_rng(3)
for v,x in C:
    a=lvl(tts(x,v,1.05),.08)
    for r in(0,1): p=rng.integers(0,3*sr)+r*3*sr; e=min(len(o),p+len(a)); o[p:e]+=a[:e-p]*rng.uniform(.5,1)
o=fx(o,'lowpass=f=2600,highpass=f=220,aecho=0.8:0.6:45|80:0.4|0.3'); sf.write(root+'/assets/audio/crowd.wav',lvl(o,.12),sr,subtype='PCM_16')
print('total %.1f'%t); p=None
for x in T: print('%-8s %s %.2f-%.2f'%(x['scene'],x['who'],x['start'],x['end']))
