# Narration: one take per sentence (Kokoro am_michael), joined with set pauses. Writes narration.wav + timing.json.
import json,sys,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from kokoro_onnx import Kokoro
m,root,speed=sys.argv[1],sys.argv[2],float(sys.argv[3])
k=Kokoro(m+'/kokoro-v1.0.onnx',m+'/voices-v1.0.bin'); S=json.load(open(root+'/tools/script.json'))
def say(t):
    a,sr=k.create(t,voice='am_michael',speed=speed,lang='en-us'); e=np.where(abs(a)>.01)[0]
    return a[max(0,e[0]-240):e[-1]+1600]
L=[(s,l) for s,ls in S for l in ls]; sr=24000
A=[say(l[0]) for _,l in L]
t=.15; out=[np.zeros(int(t*sr))]; T=[]
for (s,l),a in zip(L,A):
    a=a*(.12/np.sqrt(np.mean(np.sort(a*a)[len(a)//2:]))); d=len(a)/sr
    c=[x for x in l[1].split('|') if x]; txt=[x.strip() for x in l[0].replace('...',',').split()]
    w=[max(3,len(k.tokenizer.phonemize(x.replace('*','').lower(),'en-us'))) for x in c]; q=np.cumsum([0]+w)/max(1,sum(w))
    T.append(dict(scene=s,start=round(t,3),end=round(t+d,3),caps=[[x,round(t+d*q[i],3),round(t+d*q[i+1],3)] for i,x in enumerate(c)]))
    g=np.zeros(int(l[2]*sr)); out+=[a,g]; t+=(len(a)+len(g))/sr
o=np.concatenate(out); o=np.tanh(o*1.2)/1.2
sf.write(root+'/assets/audio/narration.wav',o,sr,subtype='PCM_16')
json.dump(dict(total=round(t,3),lines=T),open(root+'/tools/timing.json','w'),indent=1)
print('total %.1f'%t,'words',sum(len(l[0].split()) for _,l in L))
p=None
for x in T:
    if x['scene']!=p: p=x['scene']; print(p,x['start'])
