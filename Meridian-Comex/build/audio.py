"""Trilha pop e efeitos sintetizados (livres de licença), mixados sob a voz. Grava build/mix.wav."""
import json, numpy as np, wave
from pathlib import Path
SR=48000; D=60.0; N=int(SR*D); T=json.load(open('build/timing.json')); rng=np.random.default_rng(7)
def o(x):
    for a,b,n in T['segs']:
        if x<a: return n
        if x<=b: return n+(x-a)/T['tempo']
    return 59.2
def rd(p):
    w=wave.open(str(p)); x=np.frombuffer(w.readframes(10**9),np.int16).astype(float)/32768; x=x.reshape(-1,w.getnchannels()).mean(1)
    return x if w.getframerate()==SR else np.interp(np.arange(0,len(x),w.getframerate()/SR),np.arange(len(x)),x)
def put(buf,x,t,g=1.0):
    i=int(t*SR); 
    if i<0 or i>=len(buf): return
    x=x[:len(buf)-i]; buf[i:i+len(x)]+=x*g
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def filt(x,lo=0,hi=24000):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/hi)**6)*(1-1/(1+(f/max(lo,1))**6)); return np.fft.irfft(X,len(x))
mus=np.zeros(N); drums=np.zeros(N)
beat=60/118; hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=.34): n=int(.6*SR); t=np.arange(n)/SR; f=hz(m); return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t/.08)+.18*np.sin(8*np.pi*f*t)*np.exp(-t/.03))*env(n,.003,d/2)
def bass(m,d): n=int(d*SR); t=np.arange(n)/SR; f=hz(m); x=sum(np.sin(2*np.pi*f*k*t)/k**1.6 for k in range(1,6)); return x*np.minimum(t/.006,1)*np.minimum((d-t)/.03,1)
def pad(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*hz(m)*c*t)+.3*np.sin(4*np.pi*hz(m)*c*t) for m in ms for c in (.997,1.003)); return x*np.minimum(t/.12,1)*np.minimum((d-t)/.12,1)
n=int(.32*SR); t=np.arange(n)/SR; kick=np.sin(2*np.pi*(48*t+ (150-48)*.03*(1-np.exp(-t/.03))))*np.exp(-t/.11)
n=int(.22*SR); clap=filt(rng.standard_normal(n),900,7000)*env(n,.001,.05); n=int(.06*SR); hat=filt(rng.standard_normal(n),7000)*env(n,.001,.014)
ch=[(48,[60,64,67,71]),(55,[59,62,67,71]),(57,[60,64,69,72]),(53,[60,65,69,72])]   # C G Am F
mel=[0,2,3,1,2,3,2,1]
bars=int(D/(4*beat))+1; end=o(65.98); quiet=[(o(45.9),o(48.9)),(o(63.3),o(65.95))]
for b in range(bars):
    r,c=ch[b%4]; t0=b*4*beat
    if t0>=D: break
    q=any(a-.3<=t0+beat<e for a,e in quiet); intro=t0<o(7.0)
    put(mus,pad([m-12 for m in c],4*beat),t0,.035)
    for k in range(8):
        tt=t0+k*beat/2
        put(mus,pluck(c[mel[(k+b)%8]]+12),tt,.17 if not q else .09)
        if not q: put(mus,bass(r-12,beat*.42),tt,.13 if k%2==0 else .09); put(drums,hat,tt+beat/4*0,.10 if k%2 else .05)
    for k in range(4):
        if not q: put(drums,kick,t0+k*beat,.5 if not intro else .32)
        if k%2 and not q and not intro: put(drums,clap,t0+k*beat,.22)
side=np.ones(N)                                                     # respiro no bumbo
for k in range(int(D/beat)): i=int(k*beat*SR); m=int(.2*SR); side[i:i+m]*=(.55+.45*np.linspace(0,1,m))[:len(side[i:i+m])]
music=mus*side+drums; tt=np.arange(N)/SR; music*=np.minimum(tt/.15,1)*np.clip((D-tt)/.7,0,1)
# efeitos
P=Path('../Meridian-Agro/Sources/audio'); S={k:rd(P/f'sfx-{k}.wav') for k in 'pop click impact lock ping barfill whoosh-a whoosh-b'.split()}
S={k:v/np.abs(v).max() for k,v in S.items()}
n=int(.75*SR); t=np.arange(n)/SR; w=filt(rng.standard_normal(n),250,5200); S['onda']=w/np.abs(w).max()*np.sin(np.pi*t/.75)**2
n=int(.6*SR); t=np.arange(n)/SR; S['baque']=(np.sin(2*np.pi*(42*t+4*(1-np.exp(-t/.04))))*np.exp(-t/.16)+.25*filt(rng.standard_normal(n),80,1400)*np.exp(-t/.05))
n=int(1.3*SR); t=np.arange(n)/SR; S['buzina']=sum(np.sin(2*np.pi*f*k*t)/k for f in (98,147) for k in (1,2,3,4))*np.minimum(t/.08,1)*np.clip((1.3-t)/.4,0,1)/4
n=int(.5*SR); t=np.arange(n)/SR; S['moeda']=(np.sin(2*np.pi*1319*t)*(t<.07)+np.sin(2*np.pi*1976*t)*(t>=.07))*np.exp(-t/.13)
S['alerta']=np.concatenate([np.sign(np.sin(2*np.pi*420*np.arange(int(.09*SR))/SR))*.5,np.zeros(int(.05*SR))]*2)
cues=[('alerta',4.82,.28),('baque',4.82,.6),('whoosh-a',5.5,.4),('lock',6.3,.5),('whoosh-b',6.45,.4),('impact',7.45,.5),('moeda',9.2,.4),('pop',10.3,.4),('pop',10.45,.3),('pop',10.6,.3),('pop',10.9,.5),('lock',12.04,.6),
('buzina',14.6,.32),('pop',15.3,.5),('ping',18.44,.5),('moeda',19.95,.4),('moeda',20.15,.3),('moeda',20.4,.25),('whoosh-b',20.6,.35),('whoosh-b',21.35,.35),('whoosh-b',22.3,.35),('impact',23.5,.55),
('pop',25.2,.45),('onda',26.35,.45),('pop',27.2,.5),('pop',27.7,.5),('pop',28.25,.5),('pop',29.2,.4),('lock',31.6,.4),('lock',32.86,.4),('lock',33.12,.4),('lock',33.8,.4),('impact',34.38,.6),('impact',38.5,.6),('impact',39.4,.6),
('whoosh-a',42.35,.35),('whoosh-a',43.7,.35),('ping',44.2,.35),('pop',46.05,.5),('baque',48.95,1.0),('impact',48.95,.5),('whoosh-a',49.5,.35),('pop',49.75,.35),('moeda',51.5,.4),('ping',52.36,.45),('ping',54.7,.45),('ping',55.66,.45),('impact',56.9,.4),
('lock',59.2,.6),('buzina',60.6,.3),('ping',61.26,.4),('baque',63.38,.9),('pop',66.15,.5),('click',66.75,1.0),('ping',66.85,.45),('pop',69.94,.4),('impact',71.1,.45)]
fx=np.zeros(N)
for k,x,g in cues: put(fx,S[k],o(x),g)
for x in (7.2,14.2,24.65,29.1,45.85,50.62,57.3,65.98): put(fx,S['onda'],o(x)-.36,.55)
v=np.zeros(N); put(v,rd('build/voz.wav'),0)
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); duck=1-.38*np.clip(e/.03,0,1); duck=np.convolve(duck,np.ones(7200)/7200,'same')
rms=lambda x:np.sqrt(np.mean(x**2)); vr=rms(v[np.abs(v)>.01])
music*=vr*10**(-11/20)/rms(music)*duck; mix=v+music+fx*.42
print('voz-musica dB',round(20*np.log10(vr/rms(music)),1),'pico',np.abs(mix).max().round(2))
mix=np.tanh(mix*.8/1.0)
w=wave.open('build/mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
