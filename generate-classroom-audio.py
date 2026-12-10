import asyncio, pathlib, edge_tts
rows = [["Oggi impariamo a salutare e presentarci. Alla fine saprai iniziare una conversazione in inglese.","Hello! Nice to meet you."],["Good morning si usa al mattino, good afternoon nel pomeriggio, good evening quando incontri qualcuno di sera. Good night si usa per congedarsi la sera.","Good morning! Good afternoon! Good evening! Good night!"],["Per dire il tuo nome usa My name is oppure I am. Per chiedere il nome usa What is your name? La forma breve è What’s your name?","What’s your name? My name is Lilly."],["How are you significa come stai. Puoi rispondere I’m fine, thanks. And you? Ricorda che I’m è la forma breve di I am.","How are you? I’m fine, thanks. And you?"],["Ascolta il dialogo e ripeti ogni frase ad alta voce. Immagina di conoscere una nuova compagna di università.","Hi! I’m Lilly. What’s your name? — I’m Emma. Nice to meet you! — Nice to meet you too!"],["Bravissima! Ora prova a salutare, dire il tuo nome e chiedere come sta una persona. Poi completa gli esercizi qui sotto.","Well done! See you soon!"]]
async def main():
 p=pathlib.Path('classroom-audio'); p.mkdir(exist_ok=True)
 for i,(it,en) in enumerate(rows,1):
  for lang,t,voice in [('it',it,'it-IT-ElsaNeural'),('en',en,'en-GB-SoniaNeural')]:
   await edge_tts.Communicate(t,voice,rate='-5%').save(str(p/f'{i}-{lang}.mp3'))
asyncio.run(main())
