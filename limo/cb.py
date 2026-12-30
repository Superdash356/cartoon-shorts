import json,sys,os,re,difflib,torch,torchaudio as ta
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
voice,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); L=json.load(open('limo/lines.json'))['lines']
torch.set_num_threads(os.cpu_count()); m=ChatterboxTTS.from_pretrained(device='cpu'); w=WhisperModel('small.en',device='cpu',compute_type='int8'); ref=None if voice=='builtin' else f'limo/ref_{voice}.wav'; norm=lambda s:re.sub(r"[^a-z' ]",' ',s.lower().replace('50','fifty').replace('15','fifteen').replace('1st','first').replace('3','three').replace('2','two')).split(); rep=[]
for i,(t,ex,cfg) in enumerate(L):
    for k in range(3):
        torch.manual_seed(100*i+k+7); a=m.generate(t,audio_prompt_path=ref,exaggeration=ex,cfg_weight=cfg,temperature=.75); p=f'{out}/{i:02d}_{k}.wav'; ta.save(p,a,m.sr)
        sg,_=w.transcribe(p,word_timestamps=True,language='en'); W=[(x.word.strip(),round(x.start,3),round(x.end,3)) for s in sg for x in s.words]; r=difflib.SequenceMatcher(None,norm(t),norm(' '.join(x[0] for x in W))).ratio(); rep.append(dict(i=i,k=k,match=round(r,2),dur=round(a.shape[-1]/m.sr,2),words=W)); print(i,k,round(r,2),rep[-1]['dur'],' '.join(x[0] for x in W),flush=True)
    json.dump(rep,open(f'{out}/takes.json','w'))
