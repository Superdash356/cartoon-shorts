import json,sys,os,torch,torchaudio as ta
from chatterbox.tts import ChatterboxTTS
v=sys.argv[1]; o='takes_'+v; os.makedirs(o,exist_ok=True); m=ChatterboxTTS.from_pretrained(device='cpu'); ref=None if v=='builtin' else f'voice/ref_{v}.wav'
for i,(t,e,c) in enumerate(json.load(open('voice/lines.json'))):
    for k in range(4 if i<8 else 6):
        torch.manual_seed(50*i+k+3); a=m.generate(t,audio_prompt_path=ref,exaggeration=e,cfg_weight=c,temperature=.85); ta.save(f'{o}/{i:02d}_{k}.wav',a,m.sr); print(i,k,a.shape[-1]/m.sr,flush=True)
