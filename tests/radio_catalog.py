"""Test the radio catalog compiler with a tagged two-song, multi-part playlist."""
import io, json, shutil, struct, sys, tempfile, unittest, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import vehicle_radio as r

def tagged(frames,title,artist):
    buf=io.BytesIO()
    with wave.open(buf,'wb') as out:
        out.setparams((1,2,48000,0,'NONE','none'));out.writeframes(b'\0\0'*frames)
    def chunk(tag,data):return tag+struct.pack('<I',len(data))+data+b'\0'*(len(data)%2)
    rest=buf.getvalue()[8:]+chunk(b'LIST',b'INFO'+chunk(b'INAM',title.encode()+b'\0')+chunk(b'IART',artist.encode()+b'\0'))
    return b'RIFF'+struct.pack('<I',len(rest))+rest

class Catalog(unittest.TestCase):
    def test_playlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);assets=tmp/'radio/stations/test';assets.mkdir(parents=True)
            shutil.copyfile(ROOT/'radio/stations/drift/logo.png',assets/'logo.png')
            (assets/'one.wav').write_bytes(tagged(4000002,'Rain on Biscayne','Alba'))
            (assets/'two.wav').write_bytes(tagged(501,'Embedded','Actual artist'))
            station={'id':'test','name':'Test','logo':'radio/stations/test/logo.png','tracks':[
                {'file':'radio/stations/test/one.wav'},{'file':'radio/stations/test/two.wav','title':'Second title'}]}
            manifest=tmp/'radio/stations.json'
            manifest.write_text(json.dumps({'version':1,'slots':[None,station]+[None]*6}))
            bank={r.WORLD:b'vice-world-source 1\n'}
            r.apply(tmp,bank)
            header=bank[r.HEADER].decode()
            self.assertEqual(header.count('"Rain on Biscayne","Alba"'),2)
            self.assertIn('"Second title","Actual artist"',header)
            self.assertNotIn('"Embedded"',header)
            self.assertEqual(bank[r.WORLD].count(b' audio_emitter '),3)
            for part,n in [(0,4000000),(1,2)]:
                with wave.open(io.BytesIO(bank[f'assets/audio/vr-1-0-{part}.wav']),'rb') as wav:
                    self.assertEqual(wav.getnframes(),n)
            cfg=json.loads(manifest.read_text());cfg['slots'][1]['logo']='../outside.png';manifest.write_text(json.dumps(cfg))
            with self.assertRaises(ValueError):r.catalog(tmp,{})
    def test_checked_in_header_matches(self):
        bank={};r.catalog(ROOT,bank);self.assertEqual(bank[r.HEADER],(ROOT/r.HEADER).read_bytes())
if __name__=='__main__':unittest.main()
