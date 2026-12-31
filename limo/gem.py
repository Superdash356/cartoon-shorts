import json,sys,os,re,base64,time,wave,difflib,urllib.request,urllib.error
v=sys.argv[1]; cfg=json.load(open('limo/gemini.json')); L=[x[0] for x in json.load(open('limo/lines.json'))['lines']]; out=f'limo/takes/gem_{v}'; os.makedirs(out,exist_ok=True); AI=os.environ.get('GEMINI_KEY',''); key=(AI or os.environ.get('GOOGLE_TTS_KEY') or sys.exit('GEMINI_KEY and GOOGLE_TTS_KEY secrets are both empty')).strip()
from faster_whisper import WhisperModel
w=WhisperModel('small.en',device='cpu',compute_type='int8'); norm=lambda s:re.sub(r"[^a-z' ]",' ',s.lower().replace('50','fifty').replace('15','fifteen').replace('1st','first').replace('3','three').replace('2','two')).split(); rep=[]
def say(text,model):
    if AI:
        b={"contents":[{"parts":[{"text":f"Say this as {cfg['style']}:\n{text}"}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":v}}}}}
        r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model.replace('-pro-tts','-pro-preview-tts').replace('2.5-flash-tts','2.5-flash-preview-tts')}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
        p=json.load(urllib.request.urlopen(r,timeout=300))["candidates"][0]["content"]["parts"][0]["inlineData"]; m=re.search(r"rate=(\d+)",p.get("mimeType","")); return base64.b64decode(p["data"]),int(m.group(1)) if m else 24000
    b={"input":{"prompt":"Read this as "+cfg['style']+".","text":text},"voice":{"languageCode":"en-US","name":v,"modelName":model},"audioConfig":{"audioEncoding":"LINEAR16","sampleRateHertz":24000}}
    r=urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","X-Goog-Api-Key":key})
    d=base64.b64decode(json.load(urllib.request.urlopen(r,timeout=300))["audioContent"]); return (d[44:] if d[:4]==b'RIFF' else d),24000
T=' '.join(L)
for k in range(cfg['takes']):
    for a in range(8):
        model=("gemini-3.8-flash-tts","gemini-2.5-pro-tts","gemini-2.5-flash-tts")[a%3 if a<6 else 2]
        try: pcm,sr=say(T,model); break
        except urllib.error.HTTPError as e: print(v,k,model,'HTTP',e.code,e.read()[:200].decode(errors='ignore').replace(key,'***'),flush=True); time.sleep(20 if e.code in(429,500,503) else 1)
        except Exception as e: print(v,k,model,type(e).__name__,flush=True); time.sleep(15)
    else: continue
    p=f'{out}/{k}.wav'; f=wave.open(p,'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(pcm); f.close()
    sg,_=w.transcribe(p,word_timestamps=True,language='en'); W=[(x.word.strip(),round(x.start,3),round(x.end,3)) for s in sg for x in s.words]
    rep.append(dict(k=k,model=model,dur=round(len(pcm)/2/sr,2),match=round(difflib.SequenceMatcher(None,norm(T),norm(' '.join(x[0] for x in W))).ratio(),3),words=W)); print(v,k,model,rep[-1]['dur'],rep[-1]['match'],flush=True); time.sleep(8)
json.dump(rep,open(f'{out}/takes.json','w')); sys.exit(0 if rep else 1)
