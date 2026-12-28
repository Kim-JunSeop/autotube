import asyncio, json, sys, os, edge_tts
async def main():
    os.makedirs("out", exist_ok=True)
    for e in json.load(open("voice.json")):
      for k in range(8):
       try:
        c = edge_tts.Communicate(e["text"], e["voice"], rate=e.get("rate", "+0%"), boundary="WordBoundary")
        words = []
        with open(f"out/{e['name']}.mp3", "wb") as f:
            async for ch in c.stream():
                if ch["type"] == "audio": f.write(ch["data"])
                elif ch["type"] == "WordBoundary":
                    words.append([ch["text"], ch["offset"] / 1e7, ch["duration"] / 1e7])
        json.dump(words, open(f"out/{e['name']}.json", "w"))
        print(e["name"], len(words), words[-1]); break
       except Exception as x:
        print("retry", k, repr(x)[:120]); await asyncio.sleep(6 * (k + 1))
asyncio.run(main())
