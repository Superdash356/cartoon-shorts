import json,sys,os,re,base64,time,wave,difflib,urllib.request,urllib.error
v=sys.argv[1]; cfg=json.load(open('limo/gemini.json')); L=[x[0] for x in json.load(open('limo/lines.json'))['lines']]; out=f'limo/takes/gem_{v}'; os.makedirs(out,exist_ok=True); key=os.environ.get('GEMINI_KEY') or sys.exit('GEMINI_KEY secret is empty')
from faster_whisper import WhisperModel
w=WhisperModel('small.en',device='cpu',compute_type='int8'); norm=lambda s:re.sub(r"[^a-z' ]",' ',s.lower().replace('50','fifty').replace('15','fifteen').replace('1st','first').replace('3','three').replace('2','two')).split(); rep=[]
def say(text,model):
    b={"contents":[{"parts":[{"text":f"Say this as {cfg['style']}:\n{text}"}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":v}}}}}
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
    p=json.load(urllib.request.urlopen(r,timeout=300))["candidates"][0]["content"]["parts"][0]["inlineData"]; m=re.search(r"rate=(\d+)",p.get("mimeType","")); return base64.b64decode(p["data"]),int(m.group(1)) if m else 24000
T=' '.join(L)
for k in range(cfg['takes']):
    for a in range(8):
        model=("gemini-3.8-flash-tts","gemini-2.5-flash-preview-tts")[a>=5]
        try: pcm,sr=say(T,model); break
        except urllib.error.HTTPError as e: print(v,k,model,'HTTP',e.code,e.read()[:200].decode(errors='ignore').replace(key,'***'),flush=True); time.sleep(20*(a%5+1))
        except Exception as e: print(v,k,model,type(e).__name__,flush=True); time.sleep(15)
    else: continue
    p=f'{out}/{k}.wav'; f=wave.open(p,'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(pcm); f.close()
    sg,_=w.transcribe(p,word_timestamps=True,language='en'); W=[(x.word.strip(),round(x.start,3),round(x.end,3)) for s in sg for x in s.words]
    rep.append(dict(k=k,model=model,dur=round(len(pcm)/2/sr,2),match=round(difflib.SequenceMatcher(None,norm(T),norm(' '.join(x[0] for x in W))).ratio(),3),words=W)); print(v,k,model,rep[-1]['dur'],rep[-1]['match'],flush=True); time.sleep(8)
json.dump(rep,open(f'{out}/takes.json','w')); sys.exit(0 if rep else 1)
