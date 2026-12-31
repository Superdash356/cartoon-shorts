import base64,json,os,re,time,urllib.request,urllib.error,wave,io
KEY=os.environ["GEMINI_KEY"]; U="https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
def post(model,body,n=6,tmo=240):
    err=None
    for i in range(n):
        r=urllib.request.Request(U%model,json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":KEY})
        try: return json.load(urllib.request.urlopen(r,timeout=tmo))
        except urllib.error.HTTPError as e:
            err=f"{e.code} {e.read()[:300].decode(errors='ignore')}"
            if e.code not in(429,500,503): break
            time.sleep(12*(i+1))
        except OSError as e: err=repr(e); time.sleep(5)
    raise RuntimeError(f"{model}: {err}")
def tts(text,style,voice,path):
    sc={"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}
    vs=[("gemini-3.8-flash-tts",{"text":text,"speech_metadata":{"style":style}}),("gemini-3.8-flash-tts",{"text":f"Say this as {style}:\n{text}"})]
    err=None
    for j,(m,p) in enumerate(vs):
        try:
            d=post(m,{"contents":[{"role":"user","parts":[p]}],"generationConfig":sc})
            q=d["candidates"][0]["content"]["parts"][0]["inlineData"]; b=base64.b64decode(q["data"])
            if b[:4]!=b"RIFF":
                x=re.search(r"rate=(\d+)",q.get("mimeType","")); o=io.BytesIO(); w=wave.open(o,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(x[1]) if x else 24000); w.writeframes(b); w.close(); b=o.getvalue()
            open(path,"wb").write(b); return j
        except Exception as e: err=e; print("tts",voice,j,str(e)[:300],flush=True)
    return None
def ask(prompt,files):
    P=[]
    for lab,f in files:
        P+=[{"text":lab},{"inline_data":{"mime_type":"audio/mpeg" if f.endswith("mp3") else "audio/wav","data":base64.b64encode(open(f,"rb").read()).decode()}}]
    P.append({"text":prompt}); err=None
    for m in ["gemini-3.8-flash","gemini-3.5-flash-lite"]*2:
        try:
            t="".join(p.get("text","") for p in post(m,{"contents":[{"role":"user","parts":P}],"generationConfig":{"temperature":0.1,"response_mime_type":"application/json"}},3)["candidates"][0]["content"]["parts"])
            return {"model":m,"r":json.loads(t)}
        except Exception as e: err=e; print("ask",m,str(e)[:300],flush=True)
    return {"error":str(err)}
