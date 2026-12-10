# Shrink long pauses + tempo 1.1, remap Scribe word times, split into sentence phrases -> work/timing.json, audio/voice.wav
import json, re, subprocess, numpy as np, soundfile as sf
TEMPO = 1.1; SR = 44100; KEEP = 0.2; SHIFT = -0.2
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/voice_raw.mp3','-ar',str(SR),'-ac','1','work/raw.wav'])
x, _ = sf.read('work/raw.wav')
log = subprocess.run(['ffmpeg','-i','work/raw.wav','-af','silencedetect=n=-35dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',log)]; se=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',log)]
segs=[]; cur=0.0; cuts=[]
for a,b in zip(ss,se):
    if b-a > KEEP:
        m=(a+b)/2; c0=m-(b-a-KEEP)/2; c1=m+(b-a-KEEP)/2; cuts.append((c0,c1))
def remap(t):
    off=0
    for c0,c1 in cuts:
        if t>=c1: off+=c1-c0
        elif t>c0: off+=t-c0
    return (t-off)/TEMPO
keep=np.ones(len(x),bool)
for c0,c1 in cuts: keep[int(c0*SR):int(c1*SR)]=False
sf.write('work/trim.wav', x[keep], SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','work/trim.wav','-af',f'atempo={TEMPO}','audio/voice.wav'])
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','audio/voice.wav']))
W=[w for w in json.load(open('work/words_raw.json'))['words'] if w['type']=='word' and not w['text'].startswith('[') and not w['text'].endswith(']')]
words=[]
for i,w in enumerate(W):
    words.append({'i':i,'w':w['text'].strip('"'),'s':round(max(0,remap(w['start'])+SHIFT),3),'e':round(max(0,remap(w['end'])+SHIFT),3)})
phrases=[]; c=[]
for w in words:
    c.append(w['i'])
    if re.search(r'[.?!:]$', w['w']) and not (w['w'].endswith(':') and len(c)<=2 and False):
        phrases.append(c); c=[]
if c: phrases.append(c)
PH=[{'text':' '.join(words[i]['w'] for i in p),'start':words[p[0]]['s'],'end':words[p[-1]]['e'],'w0':p[0],'w1':p[-1],'spk':None} for p in phrases]
json.dump({'duration':dur,'words':words,'phrases':PH},open('work/timing.json','w'),indent=1)
print('dur',dur)
for k,p in enumerate(PH): print(k,p['start'],p['w0'],p['text'])
