import asyncio, pathlib, edge_tts, tempfile, subprocess
rows = [["Oggi impariamo a salutare e presentarci. Alla fine saprai iniziare una conversazione in inglese.","Hello! Nice to meet you."],["Good morning si usa al mattino, good afternoon nel pomeriggio, good evening quando incontri qualcuno di sera. Good night si usa per congedarsi la sera.","Good morning! Good afternoon! Good evening! Good night!"],["Per dire il tuo nome usa My name is oppure I am. Per chiedere il nome usa What is your name? La forma breve è What’s your name?","What’s your name? My name is Lilly."],["How are you significa come stai. Puoi rispondere I’m fine, thanks. And you? Ricorda che I’m è la forma breve di I am.","How are you? I’m fine, thanks. And you?"],["Ascolta il dialogo e ripeti ogni frase ad alta voce. Immagina di conoscere una nuova compagna di università.","Hi! I’m Lilly. What’s your name? — I’m Emma. Nice to meet you! — Nice to meet you too!"],["Bravissima! Ora prova a salutare, dire il tuo nome e chiedere come sta una persona. Poi completa gli esercizi qui sotto.","Well done! See you soon!"]]
segments = {
2: [('en','Good morning'),('it','si usa al mattino.'),('en','Good afternoon'),('it','nel pomeriggio.'),('en','Good evening'),('it','quando incontri qualcuno di sera.'),('en','Good night'),('it','si usa per congedarsi la sera.')],
3: [('it','Per dire il tuo nome usa'),('en','My name is'),('it','oppure'),('en','I am.'),('it','Per chiedere il nome usa'),('en','What is your name?'),('it','La forma breve è'),('en','What’s your name?')],
4: [('en','How are you?'),('it','significa come stai. Puoi rispondere'),('en','I’m fine, thanks. And you?'),('it','Ricorda che'),('en','I’m'),('it','è la forma breve di'),('en','I am.')]
}
async def main():
 p=pathlib.Path('classroom-audio'); p.mkdir(exist_ok=True)
 for i,(it,en) in enumerate(rows,1):
  for lang,t,voice in [('it',it,'it-IT-ElsaNeural'),('en',en,'en-US-EmmaNeural')]:
   dest = p/f'{i}-{lang}.mp3'
   if lang == 'it' and i in segments:
    with tempfile.TemporaryDirectory() as tmp:
     files=[]
     for j,(language,phrase) in enumerate(segments[i]):
      part=pathlib.Path(tmp)/f'{j}.mp3'
      await edge_tts.Communicate(phrase,'en-US-EmmaNeural' if language=='en' else 'it-IT-ElsaNeural',rate='-5%').save(str(part))
      files.append(part)
     listing=pathlib.Path(tmp)/'list.txt'
     listing.write_text('\n'.join("file '"+str(f)+"'" for f in files))
     subprocess.run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(listing),'-c:a','libmp3lame',str(dest)],check=True)
   else:
    await edge_tts.Communicate(t,voice,rate='-5%').save(str(dest))
asyncio.run(main())


# Generate audio for all remaining course lessons.
import json, re, asyncio
from pathlib import Path
async def generate_course():
    html=Path('index.html').read_text(encoding='utf-8')
    dec=json.JSONDecoder()
    units={}
    for m in re.finditer(r'(?:const COURSE_UNITS=|Object\.assign\(COURSE_UNITS,)(\{)',html):
        obj,_=dec.raw_decode(html[m.start(1):])
        units.update(obj)
    for uid,u in units.items():
        if uid=='course_a1_1': continue
        slides=[('Benvenuta, Lilly!',u['title'],'','')]
        theory=u['theory']
        marker=next((i for i,t in enumerate(theory) if t.startswith('ESEMPI')),-1)
        for i,t in enumerate(theory):
            if re.match(r'^(Obiettivo|SPIEGAZIONE|ESEMPI|RIEPILOGO)',t): continue
            parts=t.split(' — ')
            if len(parts)>1: slides.append(('Esempio',parts[1],parts[0],parts[1]))
            elif marker>=0 and i>marker: slides.append(('Esempio','Ascolta e ripeti.',t,''))
            else: slides.append(('Studiamo insieme',t,'',''))
        slides.append(('Tocca a te!',u['task'],u['model'],''))
        folder=Path('classroom-audio')/uid
        folder.mkdir(parents=True,exist_ok=True)
        for i,slide in enumerate(slides,1):
            for lang,t,voice in [('it',slide[1],'it-IT-ElsaNeural'),('en',slide[2],'en-US-EmmaNeural')]:
                if not t: continue
                path=folder/f'{i}-{lang}.mp3'
                if path.exists() and path.stat().st_size>100: continue
                for attempt in range(3):
                    try:
                        await edge_tts.Communicate(t,voice,rate='-5%').save(str(path))
                        break
                    except Exception:
                        path.unlink(missing_ok=True)
                        if attempt==2: raise
                        await asyncio.sleep(3*(attempt+1))
asyncio.run(generate_course())
