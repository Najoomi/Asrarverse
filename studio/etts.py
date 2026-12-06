"""edge-tts wrapper. usage: etts.py <voice> "<text>" out.mp3 [rate e.g. -5%]"""
import sys, os, asyncio
import certifi
CA = os.path.expanduser('~/.ccr/ca-bundle.crt')
if os.path.exists(CA):
    certifi.where = lambda: CA
    os.environ['SSL_CERT_FILE'] = CA
import edge_tts

async def main(voice, text, out, rate):
    await edge_tts.Communicate(text, voice, rate=rate).save(out)

if __name__ == '__main__':
    v, t, o = sys.argv[1:4]
    r = sys.argv[4] if len(sys.argv) > 4 else '+0%'
    asyncio.run(main(v, t, o, r))
