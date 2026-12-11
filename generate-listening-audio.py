import asyncio,json,re,pathlib,subprocess,tempfile
import edge_tts
bank=json.loads(re.search(r'const LISTENING_BANK=(\[.*?\]);',pathlib.Path('index.html').read_text(),re.S).group(1))
out=pathlib.Path('listening-audio');out.mkdir(exist_ok=True)
async def main():
 for i,row in enumerate(bank):
  target=out/f'{i}.mp3'
  if target.exists() and target.stat().st_size>1000: continue
  with tempfile.TemporaryDirectory() as d:
   files=[]
   for j,line in enumerate(row[2].split('|')):
    p=pathlib.Path(d)/f'{j}.mp3'
    for attempt in range(3):
     try:
      await edge_tts.Communicate(line,'en-US-EmmaNeural' if j%2==0 else 'en-US-AndrewNeural',rate={'A1':'-15%','A2':'-8%','B1':'-3%','B2':'+0%'}[row[0]]).save(str(p))
      break
     except Exception:
      if attempt==2: raise
      await asyncio.sleep(3)
    files.append(p)
   listing=pathlib.Path(d)/'concat.txt';listing.write_text('\n'.join("file '"+str(p)+"'" for p in files))
   subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c:a','libmp3lame',str(target)],check=True)
asyncio.run(main())
