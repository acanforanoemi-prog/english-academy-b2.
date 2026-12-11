import asyncio,json,re,pathlib
import edge_tts
bank=json.loads(re.search(r'const SPEAKING_BANK=(\[.*?\]);',pathlib.Path('index.html').read_text(),re.S).group(1))
out=pathlib.Path('speaking-audio');out.mkdir(exist_ok=True)
async def main():
 for i,row in enumerate(bank):
  p=out/f'{i}.mp3'
  if p.exists() and p.stat().st_size>1000: continue
  for attempt in range(3):
   try:
    await edge_tts.Communicate(row[3],'en-US-EmmaNeural',rate={'A1':'-15%','A2':'-8%','B1':'-3%','B2':'+0%'}[row[0]]).save(str(p))
    break
   except Exception:
    if attempt==2: raise
    await asyncio.sleep(3)
asyncio.run(main())
