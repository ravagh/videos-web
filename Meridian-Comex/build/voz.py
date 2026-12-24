"""Voz final: encurta pausas, acelera de leve (sem mudar o tom) e remapeia as palavras. Grava build/voz.wav e build/timing.json."""
import json, subprocess, re, numpy as np, wave
SR=48000; KEEP=.20; END=59.2
subprocess.run("ffmpeg -v error -y -i media/narracao-original.mp3 -ar 48000 -ac 1 -c:a pcm_s16le build/_raw.wav",shell=True,check=True)
x=np.frombuffer(wave.open('build/_raw.wav').readframes(10**9),np.int16).astype(float)/32768
log=subprocess.run("ffmpeg -hide_banner -i media/narracao-original.mp3 -af silencedetect=-35dB:d=0.22 -f null -",shell=True,capture_output=True,text=True).stderr
ss=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',log)]; se=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',log)]
total=len(x)/SR; segs=[]; pos=0
for a,b in zip(ss,se):
    if b>=total-.05 or b-a<=KEEP: continue
    segs.append([pos,a+KEEP/2]); pos=b-KEEP/2
segs.append([pos,min(total,72.2)])
out=np.zeros(0); marks=[]; f=int(.008*SR)
for a,b in segs:
    s=x[int(a*SR):int(b*SR)].copy(); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    marks.append([a,b,len(out)/SR]); out=np.concatenate([out,s])
tempo=len(out)/SR/END
w=wave.open('build/_cut.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
subprocess.run(f"ffmpeg -v error -y -i build/_cut.wav -af rubberband=tempo={tempo}:formant=preserved:pitchq=quality,highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-1.5:LRA=7 -ar 48000 build/voz.wav",shell=True,check=True)
m=[[a,b,n/tempo] for a,b,n in marks]
def M(t):
    for a,b,n in m:
        if t<a: return n
        if t<=b: return n+(t-a)/tempo
    return END
caps=json.load(open('transcripts/narracao-original.captions.json')); W=[]
for c in caps:
    t=c['text'].strip()
    if t=='.000': W[-1].update(text='2.000',endMs=round(M(c['endMs']/1000)*1000)); continue
    if t=='a' and abs(c['startMs']-3340)<30: t='à'          # "exposto ... à mesma moeda"
    W.append({'text':t,'startMs':round(M(c['startMs']/1000)*1000),'endMs':round(M(c['endMs']/1000)*1000)})
json.dump({'tempo':tempo,'segs':m,'words':W},open('build/timing.json','w'),ensure_ascii=False)
print('tempo',round(tempo,3),'cortado',round(total-len(out)/SR,2),'fim',W[-1], [w['text'] for w in W[:14]])
