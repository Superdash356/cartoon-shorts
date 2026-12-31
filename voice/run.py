import sys,os,json; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from g import *
ref,out=sys.argv[1:]; os.makedirs(out,exist_ok=True)
A=ask("""This is the soundtrack of a viral cartoon short. Study ONLY the narrator's delivery. Return JSON: {"lines":[{"start":s,"end":s,"text":str,"delivery":"precise note on pitch movement, volume, speed, emotion, stressed words, elongated vowels"}],"voice":"gender, apparent age, accent, register, timbre, character","overall_delivery":str,"final_word":"exactly how the last shouted word is performed: pitch path, length of each vowel, rasp, falsetto, crowd or layers, effects","music_and_sfx":[{"t":s,"what":str}],"director_note":"one sentence (max 40 words) telling a voice actor how to deliver a different script with the same energy"}""",[("Reference:",ref)])
json.dump(A,open(out+"/ref_notes.json","w"),indent=1)
note=A.get("r",{}).get("director_note","hyped cartoon narrator") if isinstance(A.get("r"),dict) else "hyped cartoon narrator"
T="Did you know farmers feed their cows MAGNETS?! Because cows will eat ANYTHING! Nails! Screws! Even barbed WIRE! So if she eats one wheel... TWO wheels! FOUR wheels!! And a whole ENGINE?! She becomes a... MOOOOOOO-GAAAAAH-TEEEEEEEE!!!"
V=["Puck","Fenrir","Leda","Zephyr","Laomedeia","Sadachbia","Autonoe","Achird","Zubenelgenubi","Iapetus","Orus","Aoede","Pulcherrima","Charon"]
with ThreadPoolExecutor(4) as ex: R=dict(zip(V,ex.map(lambda v:tts(T,note,v,f"{out}/aud_{v}.wav"),V)))
json.dump(R,open(out+"/mode.json","w"))
ok=[v for v in V if R[v] is not None]
J=ask("""The first clip is the REFERENCE. Each later clip is a voice auditioning a different script for the same style of video. Ignore words, music and effects. Compare voice type and delivery with the reference. Return JSON list sorted best first: [{"voice":str,"timbre_match":0-10,"energy_match":0-10,"final_shout":0-10,"natural":0-10,"overall":0-10,"note":str}] covering every audition. Be strict and use the whole scale.""",[("REFERENCE",ref)]+[(f"AUDITION {v}",f"{out}/aud_{v}.wav") for v in ok]) if ok else {}
json.dump(J,open(out+"/judge.json","w"),indent=1)
