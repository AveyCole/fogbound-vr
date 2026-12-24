import unittest, json, struct, re
from pathlib import Path
import disc_maps
class Layout(unittest.TestCase):
    def test_tables(self):
        root=Path(__file__).resolve().parent
        tables=json.loads((root/'layout.json').read_bytes())
        self.assertEqual(len(tables),43)
        counts=[0,0,0,0]
        for mp,table in tables.items():
            self.assertRegex(mp,r'^map\d_s\d\d$')
            for name,kind,a,size,local,offset,n in table:
                self.assertRegex(name,r'^\w+$')
                self.assertIn(kind,{'data','bss','rodata'})
                self.assertTrue(a>0 and a&(a-1)==0)
                self.assertIn(local,(0,1))
                self.assertTrue(0<=n<=size and 0<=offset<=1741*2048-n)
                counts[0 if n==0 else 1 if n==size else 2 if size!=1872 else 3]+=1
        self.assertEqual(counts,[1356,377,213,1])
    def test_camera(self):
        code=list(disc_maps.camera(bytes(1224)))
        self.assertEqual(code.count('.quad 0'),72)
        with self.assertRaises(ValueError):list(disc_maps.camera(bytes(1223)))
        with self.assertRaises(ValueError):list(disc_maps.camera(bytes(4)+struct.pack('<I',123)+bytes(1216)))
if __name__=='__main__':unittest.main()


