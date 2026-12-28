# Rough offline mix from index.html: how far each voice line sits above everything else, in dB.
import re,json,sys,subprocess,numpy as np
root=sys.argv[1]; sr=16000; h=open(root+'/index.html').read(); J=json.load(open(root+'/tools/timing.json')); N=int(J['total']*sr)+sr
V=np.zeros(N);O=np.zeros(N);M=np.zeros(N);F=[]
for tag in re.findall(r'<audio [^>]*>',h):
    g=lambda k,d='0':(re.search(k+r'="([^"]*)"',tag) or [0,d])[1]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-ss',g('data-media-start'),'-t',g('data-duration'),'-i',root+'/'+g('src'),'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4')*float(g('data-volume'))
    fo=int(float(g('data-fade-out'))*sr); a=a.copy()
    if fo: a[-fo:]*=np.linspace(1,0,min(fo,len(a)))
    i=int(float(g('data-start'))*sr); id_=g(' id'); (V if id_=='voices' else M if id_=='music' else O)[i:i+len(a)]+=a[:N-i]
    F.append((id_,float(g('data-start')),np.sqrt((a**2).mean()),abs(a).max()))
# weight towards what the ear (and a phone speaker) hears
def w(x): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X*(f>250)*(f<5500),len(x))
V,O,M=map(w,(V,O,M)); db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
L=[l for l in J['lines'] if l['who']!='-']; print('overlapping lines:',sum(b['start']<a['end'] for a,b in zip(L,L[1:])),' shortest pause when the speaker changes: %.2fs'%min(b['start']-a['end'] for a,b in zip(L,L[1:]) if a['who']!=b['who']))
for l in J['lines']:
    if l['who']=='-': continue
    s=slice(int(l['start']*sr),int(l['end']*sr)); print('%-8s%s %5.1fs voice %.0f  music %.0f  fx %.0f  lead %.1f%s'%(l['scene'],l['who'],l['start'],db(V[s]),db(M[s]),db(O[s]),db(V[s])-db(M[s]+O[s]),'  <<' if db(V[s])-db(M[s]+O[s])<9 else ''))
for id_,a,b in(('engine',0,0),('dinner',0,0)): pass
print('gaps:',[(k,round(db((M+O)[int(a*sr):int(b*sr)]))) for k,a,b in((n+str(i),x['end'],y['start']) for i,(x,y) in enumerate(zip(J['lines'],J['lines'][1:])) for n in[x['scene']] if y['start']-x['end']>.6)])
