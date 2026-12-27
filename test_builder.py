"""Safety checks for the builder. No network, headset, signing key or game file is used."""
import io,json,os,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
import engine as e, source as s, host as h, toolbox as tb, android as ap, girl

def archive(path,files,root='repo-1'):
    with zipfile.ZipFile(path,'w') as z:
        for k,v in files.items():z.writestr(root+'/'+k,v)
class Temp(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.tmp=Path(t.name)

class Fetch(Temp):
    def reply(self,data):
        class R(io.BytesIO):
            def __exit__(self,*a):pass
        return R(data)
    def good(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:z.writestr('r/a','x')
        return b.getvalue()
    def test_downloads_once_from_the_fixed_versions(self):
        urls=[]
        def opener(q,timeout):urls.append(q.full_url);return self.reply(self.good())
        for _ in range(2):got=s.fetch(self.tmp/'p',lambda t:None,opener)
        self.assertEqual(urls,['https://codeload.github.com/%s/zip/%s'%(r,c) for _,r,c,_ in s.PUBLIC])
        self.assertTrue(all(p.is_file() for p,_ in got));self.assertEqual(list((self.tmp/'p').glob('*.part')),[])
    def test_damaged_download_is_not_kept(self):
        for data in (b'',b'<html>',self.good()[:-9]):
            with self.assertRaisesRegex(RuntimeError,'incomplete'):s.fetch(self.tmp/'p',lambda t:None,lambda q,timeout:self.reply(data))
            self.assertEqual(list((self.tmp/'p').glob('*.zip')),[])
    def test_damaged_cache_is_replaced(self):
        (self.tmp/'p').mkdir();(self.tmp/'p'/s.archive_name(*s.PUBLIC[0][1:3])).write_bytes(b'bad')
        s.fetch(self.tmp/'p',lambda t:None,lambda q,timeout:self.reply(self.good()))
        self.assertTrue(all(s.intact(p) for p in (self.tmp/'p').glob('*.zip')))
    def test_offline_and_oversized(self):
        def off(q,timeout):raise OSError('no route')
        with self.assertRaisesRegex(RuntimeError,'connection'):s.fetch(self.tmp/'p',lambda t:None,off)
        with patch.object(s,'LIMIT',10),self.assertRaisesRegex(RuntimeError,'larger'):s.fetch(self.tmp/'p',lambda t:None,lambda q,timeout:self.reply(self.good()))

class Assemble(Temp):
    BASE=b'one\r\ntwo\r\nthree\r\n'
    def package(self,files,own=()):
        p=self.tmp/'pack.zip'
        with zipfile.ZipFile(p,'w') as z:
            z.writestr('manifest.json',json.dumps(dict(format=1,files=files)))
            for k,v in dict(own).items():z.writestr('files/'+k,v)
        return p,s.digest(p.read_bytes())
    def run_it(self,files,own=(),public=None):
        archive(self.tmp/'pub.zip',{'src/a.c':self.BASE} if public is None else public)
        p,h=self.package(files,own)
        return s.assemble(p,h,[(self.tmp/'pub.zip','')],self.tmp/'out')
    def entry(self,kind,data,**k):return dict(kind=kind,sha256=s.digest(data),**k)
    def test_every_kind(self):
        lf=self.BASE.replace(b'\r',b'');new=b'one\nNEW\nthree\n'
        self.assertEqual(self.run_it({'g/a.c':self.entry('public',lf,path='src/a.c',eol='lf'),'g/b.c':self.entry('changed',new,path='src/a.c',eol='lf',steps=[[0,1],'NEW\n',[2,3]]),
            'x/own.h':self.entry('own',b'mine'),'x/same.h':self.entry('own',b'mine',same_as='x/own.h')},{'x/own.h':'mine'}),4)
        self.assertEqual([(self.tmp/'out'/n).read_bytes() for n in ('g/a.c','g/b.c','x/own.h','x/same.h')],[lf,new,b'mine',b'mine'])
    def test_changed_public_source_stops(self):
        f={'g/a.c':self.entry('public',self.BASE,path='src/a.c',eol='raw')}
        with self.assertRaisesRegex(RuntimeError,'Source check'):self.run_it(f,public={'src/a.c':self.BASE+b' '})
    def test_missing_public_file_stops(self):
        with self.assertRaisesRegex(RuntimeError,'Missing: src/a.c'):self.run_it({'g/a.c':self.entry('public',b'',path='src/a.c',eol='raw')},public={'src/b.c':'x'})
        self.assertFalse((self.tmp/'out').exists())
    def test_changed_package_stops(self):
        p,h=self.package({})
        p.write_bytes(p.read_bytes()+b'x')
        with self.assertRaisesRegex(RuntimeError,'Download the builder again'):s.assemble(p,h,[],self.tmp/'out')
    def test_unsafe_names(self):
        for bad in ('../escape','/root','Q:/top','one\\two','safe/file.','LPT1.txt','name:stream','empty//part','SAFE/File','a/../b','tab\tname','a/con/b','Nul .x','com\u00b9'):
            with self.subTest(bad),self.assertRaisesRegex(RuntimeError,'Unsafe'):
                self.run_it({'safe/file':self.entry('own',b'x'),bad:self.entry('own',b'x')},{'safe/file':'x'})
            self.assertFalse((self.tmp/'out').exists())
    def test_line_ranges(self):
        for steps in ([[0,4]],[[2,1]],[[1,2],[0,1]],[[-1,1]],[[1,1]]):
            with self.subTest(steps),self.assertRaisesRegex(RuntimeError,'line range'):s.combine(self.BASE,steps)
        self.assertEqual(s.combine(self.BASE,[[0,1],'\udcff\n']),b'one\r\n\xff\n')

class Lock(unittest.TestCase):
    def test_android_files_match_their_lock(self):
        import ndk_runtime
        with zipfile.ZipFile(Path(__file__).resolve().parent/'fogbound-source.zip') as z:
            files=json.loads(z.read('manifest.json'))['files'];lock=json.loads(z.read('files/pack/inputs.json'))
        self.assertEqual(lock.pop(ndk_runtime.KEY),ndk_runtime.RUNTIME)
        self.assertEqual(lock,{k[5:]:v['sha256'] for k,v in files.items() if k.startswith('pack/') and k!='pack/inputs.json'})

class Copies(unittest.TestCase):
    def test_copies(self):
        base=b'one\r\ntwo\r\nthree\r\n'
        self.assertEqual(s.combine(base,['a',{'copy':[5,8]},'b',[0,1],{'copy':[0,3]}]),b'atwobone\r\none')
        for bad in ([-1,2],[3,3],[4,2],[0,99]):
            with self.subTest(bad),self.assertRaisesRegex(RuntimeError,'copy range'):s.combine(base,[{'copy':bad}])

class Package(unittest.TestCase):
    """The real package next to this file."""
    def test_contents(self):
        here=Path(__file__).resolve().parent;p=here/'fogbound-source.zip';ref=json.loads((here/'reference.json').read_text())
        self.assertEqual(set(ref),{'version','package','native'});self.assertEqual(s.digest(p.read_bytes()),ref['package'])
        with zipfile.ZipFile(p) as z:
            files=json.loads(z.read('manifest.json'))['files'];s.safe(files)
            own={'files/'+k for k,v in files.items() if v['kind']=='own' and 'same_as' not in v}
            self.assertEqual(set(z.namelist()),own|{'manifest.json'})
            for k,v in files.items():
                if v['kind']=='own':self.assertEqual(s.digest(z.read('files/'+v.get('same_as',k))),v['sha256'])
                # Decompiled folders may only appear as references to the public files.
                # These three are ours; they sit there because game files include them.
                if k.startswith(('g/src/','g/include/','p/')) and k not in ('g/src/bodyprog/sys/pc_ot_address.h','g/include/bodyprog/taken95.h','g/src/maps/characters/crash94.inc'):self.assertNotEqual(v['kind'],'own',k)
            for name in z.namelist():
                if name in ('files/cab/donor.bin','files/cab/shade.bin'):
                    continue
                self.assertFalse(name.lower().endswith(('.bin','.iso','.cue','.apk','.p12','.dpapi','.jks','.pass','libmain.so')),name)

class QuestRelease(unittest.TestCase):
    def setUp(self):
        self.z=zipfile.ZipFile(Path(__file__).resolve().parent/'fogbound-source.zip')
        self.addCleanup(self.z.close)

    def test_distribution_identity_and_permissions(self):
        import xml.etree.ElementTree as ET
        root=ET.fromstring(self.z.read('files/pack/android/AndroidManifest.xml'))
        android='{http://schemas.android.com/apk/res/android}'
        self.assertEqual(root.get('package'),e.APP)
        self.assertEqual(e.APP,'com.aveycole.fogboundlocal')
        self.assertNotIn('android.permission.MANAGE_EXTERNAL_STORAGE',
                         [node.get(android+'name') for node in root.findall('uses-permission')])
        activities={a.get(android+'name'):a for a in root.findall('application/activity')}
        self.assertEqual(activities['.MainActivity$Setup'].get(android+'exported'),'false')
        self.assertEqual(activities[e.APP+'.MainActivity'].get(android+'exported'),'true')
        dex=self.z.read('files/pack/shell/classes.dex')
        self.assertIn(b'Lcom/aveycole/fogboundlocal/MainActivity$Setup;',dex)
        self.assertNotIn(b'fogboundtest100',dex)

    def test_no_controller_injection_or_test_app(self):
        for name in self.z.namelist():
            if name.endswith(('.inc','.c','.cpp','.java','.xml','.json')):
                data=self.z.read(name)
                for marker in (b'fogboundtest100',b'Smoke100',b'/control100'):
                    self.assertFalse(marker in data,name)

    def test_audio_follows_imported_disc(self):
        for name in ('break57.inc','title78c.inc'):
            key,=[k for k in self.z.namelist() if k.endswith('/'+name)]
            code=self.z.read(key)
            self.assertIn(b'PcPort_GetGameDiscPath()',code)
            self.assertNotIn(b'/gamedata/Silent Hill (USA).bin',code)

class Build(Temp):
    def test_wrong_disc(self):
        image=self.tmp/'wrong.bin';image.write_bytes(b'bad')
        with self.assertRaisesRegex(RuntimeError,'unmodified'):e.build(image,self.tmp/'result',True)
        self.assertFalse((self.tmp/'result').exists())
    def staged(self,unsigned):
        """Run the whole engine with stand-ins for the disc, tools and compiler."""
        img=self.tmp/'disc.bin';img.write_bytes(b'd');lib=b'\0'*0x340+bytes.fromhex('040000001400000003000000474e5500')+b'i'*20+b'code'
        import hashlib;cfg=dict(version='T1',package='p',native=hashlib.sha256(lib[:0x350]+bytes(20)+lib[0x364:]).hexdigest())
        (self.tmp/'home').mkdir();(self.tmp/'home/reference.json').write_text(json.dumps(cfg));(self.tmp/'home/android.py').write_text('')
        def native(src,obj,llvm,rep):
            obj.mkdir();(obj/'libmain.so').write_bytes(self.lib);return obj/'libmain.so'
        self.lib=lib;signed=[]
        def call(a,env=None):
            if '--work' in a:
                w=Path(a[a.index('--work')+1]);w.mkdir();(w/'unsigned.apk').write_bytes(b'apk')
            return ''
        import disc_maps,ndk_runtime
        with patch.multiple(e,HERE=self.tmp/'home',LOCAL=self.tmp/'local',SIZE=1,SHA=e.sha(img),call=call,tools=lambda:tb.Tools(*map(Path,'ljkab')),sign=lambda *a:signed.append(a) or self.fail('signed')),\
             patch.object(e.sources,'fetch',lambda *a:[]),patch.object(e.sources,'assemble',lambda p,h,a,d:(d/'pack').mkdir(parents=True)),patch.object(e.scene,'generate',lambda *a:None),\
             patch.object(disc_maps,'generate',lambda *a:None),patch.object(girl,'generate',lambda d,src:self.assertEqual(d,img)),patch.object(ndk_runtime,'materialize',lambda *a:None),patch.object(e.native,'run',native),patch.dict(os.environ):
            e.build(img,self.tmp/'out',False,unsigned=unsigned)
        return signed
    def test_unsigned_build_never_signs(self):
        self.assertEqual(self.staged(True),[]);self.assertEqual([p.name.startswith('Fogbound-XR-T1-UNSIGNED-') for p in (self.tmp/'out').iterdir()],[True])
        self.assertFalse((self.tmp/'local/signing').exists());self.assertEqual(list((self.tmp/'local').glob('compile-*')),[])
    def test_unsigned_build_is_never_installed(self):
        img=self.tmp/'d.bin';img.write_bytes(b'd')
        with patch.multiple(e,SIZE=1,SHA=e.sha(img)),self.assertRaisesRegex(RuntimeError,'cannot be installed'):e.build(img,self.tmp/'o',True,unsigned=True)

class Toolbox(Temp):
    """Unpacking the tools that come with the builder."""
    FILES={'llvm/bin/'+n+h.EXE:n.encode() for n in ('clang','ld.lld','llvm-ar','llvm-objcopy','llvm-strip')}
    def setUp(self):
        super().setUp();self.here=self.tmp/'the builder';self.here.mkdir();self.home=self.tmp/'work here'
        self.files={**self.FILES,'apksigner.jar':b'j','adb/adb'+h.EXE:b'a'};java='java' if h.WINDOWS else 'java-'+tb.platform.machine()
        for n in ('java','keytool'):self.files[java+'/bin/'+n+h.EXE]=n.encode()
        p=patch.object(tb,'HERE',self.here);p.start();self.addCleanup(p.stop)
    def pack(self,change=None,lock=None,extra=None):
        index=json.dumps({n:[s.digest(d),True] for n,d in self.files.items()}).encode()
        with zipfile.ZipFile(self.here/'tools.zip','w') as z:
            z.writestr('list.json',index)
            for n,d in self.files.items():z.writestr(n,b'changed' if n==change else d)
            if extra:z.writestr(extra,b'x')
        (self.here/'tools.json').write_text(json.dumps({k:lock or s.digest(index) for k in ('windows','mac')}))
    def find(self,config={}):
        with patch.object(tb.host,'MAC',not h.WINDOWS):return tb.find(config,self.home)
    def test_unpacks_once_and_repairs(self):
        self.pack();t=self.find();self.assertEqual(t.java.read_bytes(),b'java');self.assertEqual((t.llvm/('clang'+h.EXE)).read_bytes(),b'clang')
        if not h.WINDOWS:self.assertTrue(os.access(t.java,os.X_OK))
        with patch.object(tb,'unpack',wraps=tb.unpack),patch.object(tb.tempfile,'mkdtemp',side_effect=AssertionError('unpacked again')):self.assertEqual(self.find(),t)
        t.java.write_bytes(b'broken');self.assertEqual(self.find().java.read_bytes(),b'java')
        self.assertEqual(len(list(self.home.iterdir())),1)
    def test_damaged_or_foreign_archive(self):
        for args,words in ((dict(change='apksigner.jar'),'Damaged build tool: apksigner'),(dict(lock='0'*64),'do not belong'),(dict(extra='more.exe'),'Unexpected file')):
            self.pack(**args)
            with self.subTest(args),self.assertRaisesRegex(RuntimeError,words):self.find()
            self.assertEqual(list(self.home.iterdir()),[])
        (self.here/'tools.zip').write_bytes(b'cut off')
        with self.assertRaisesRegex(RuntimeError,'damaged'):self.find()
    def test_unsafe_names(self):
        for bad in ('../out','/root','a\\b','C:/x','a//b','./a'):
            index=json.dumps({bad:['0',False]}).encode()
            with self.subTest(bad),self.assertRaisesRegex(RuntimeError,'Unsafe'):tb.read_list(index,s.digest(index))
    def test_full_disk(self):
        self.pack()
        with patch.object(tb,'SPACE',1<<62),self.assertRaisesRegex(RuntimeError,'free space'):self.find()
    def test_own_tools_can_be_used(self):
        self.pack();sdk=self.tmp/'sdk'
        with self.assertRaisesRegex(RuntimeError,'Missing build tool'):self.find(dict(sdk=str(sdk),jdk=str(sdk)))
        self.assertFalse(self.home.exists())
        with patch.dict(os.environ,ANDROID_HOME=str(sdk)):
            (self.here/'tools.zip').unlink()
            with self.assertRaisesRegex(RuntimeError,'complete builder'):self.find()

class Girl(unittest.TestCase):
    """The ghost girl's scene. Her model comes from the disc, so these only check the arithmetic and the locks."""
    def test_arithmetic(self):
        import math
        for i in range(-700,700):self.assertAlmostEqual(girl.sine(i/50),math.sin(i/50),13)
        m=girl.times(girl.turn(0,31),girl.turn(1,-77),girl.turn(2,140))
        for a in (girl.squared([[1.02*v for v in r] for r in m]),girl.flip(girl.inverse(m))):
            for x,y in zip(a,m):
                for p,q in zip(x,y):self.assertAlmostEqual(p,q,12)
    def test_another_disc_stops(self):
        with patch.object(girl,'read',lambda *a:bytes(60160)),self.assertRaises(ValueError):girl.generate(None,None)
        with patch.object(girl,'make',lambda *a:b'x'),patch.object(girl,'read',lambda *a:b''),self.assertRaisesRegex(ValueError,'mismatch'):girl.generate(None,None)
    def test_only_our_numbers_are_shipped(self):
        self.assertEqual(len(girl.CLEAR),len(girl.FRAMES));self.assertLess(Path(girl.__file__).stat().st_size,20000)

class App(Temp):
    """Packing the finished app without Google's tools."""
    def setUp(self):
        super().setUp();self.pack=self.tmp/'pack';files={'lib/'+n:n.encode() for n in ap.SO};files.update({'shell/'+n:b'%d'%len(n)*(i+1) for i,n in enumerate(ap.SHELL)})
        files.update({'assets/a.txt':b'text','android/A.java':b'','sdl/B.java':b''})
        for n,d in files.items():(self.pack/n).parent.mkdir(parents=True,exist_ok=True);(self.pack/n).write_bytes(d)
        (self.pack/'inputs.json').write_text(json.dumps({n:s.digest(d) for n,d in files.items()}))
        self.lib=self.tmp/'libmain.so';self.lib.write_bytes(b'\x7fELF\x02\x01'+bytes(10)+b'\x03\x00\xb7\x00\x00SDL_main\x00')
        p=patch.object(ap,'HERE',self.pack.resolve());p.start();self.addCleanup(p.stop)
    def test_contents_and_alignment(self):
        with patch('sys.stdout',io.StringIO()):ap.package(self.tmp/'w',self.lib);ap.package(self.tmp/'w2',self.lib)
        apk=self.tmp/'w/unsigned.apk';self.assertTrue(ap.aligned(apk));self.assertEqual(apk.read_bytes(),(self.tmp/'w2/unsigned.apk').read_bytes())
        with zipfile.ZipFile(apk) as z:
            self.assertEqual({i.filename for i in z.infolist() if not i.compress_type},set(ap.SHELL)-{'classes.dex'});self.assertEqual(len(z.namelist()),10)
            self.assertEqual(z.read('lib/arm64-v8a/libmain.so'),self.lib.read_bytes())
    def test_misaligned_is_noticed(self):
        with zipfile.ZipFile(self.tmp/'x.apk','w') as z:
            for n in ('a','ab','abc'):z.writestr(n,b'12345')
        self.assertFalse(ap.aligned(self.tmp/'x.apk'))
    def test_changed_or_added_file_stops(self):
        for n in ('assets/new.txt','lib/libSDL2.so'):
            with self.subTest(n):
                (self.pack/n).write_bytes(b'?')
                with self.assertRaises(SystemExit):ap.package(self.tmp/'w',self.lib)

class Install(unittest.TestCase):
    def check_install(self,game='absent',pid='',should_fail=False,model='Quest 2'):
        calls=[]
        def mock(args):
            a=args[2:]
            calls.append(a)
            if a[0]=='get-state':return 'device'
            if a[0]=='install':return 'Success'
            if a[0]=='push':return ''
            if a[0]!='shell':raise AssertionError()
            s=a[1]
            if s.startswith('getprop'):return model
            if s.startswith('pidof'):return pid
            if s.startswith('if ['):return game
            if s.startswith('pm path'):return 'package:/data/app/fog/base.apk'
            if s.startswith('sha256sum'):return e.SHA
            if s.startswith(('mv -n ','rm -f ','mkdir -p ')):return ''
            raise AssertionError(s)
        with patch.object(e,'call',mock),patch.object(e,'sha',return_value=e.SHA):
            if should_fail:
                with self.assertRaises(RuntimeError):e.install('adb','private.apk','owned.bin')
            else:e.install('adb','private.apk','owned.bin')
        self.assertEqual(['install','-r','private.apk'] in calls,not should_fail)
        self.assertEqual(any(a[0]=='push' for a in calls),not should_fail and game=='absent')
        for c in calls:
            x=' '.join(c)
            self.assertNotIn('uninstall',x)
            if 'com.' in x:self.assertIn('com.aveycole.fogboundlocal',x)
            self.assertNotIn('am start',x)
    def test_running(self):self.check_install(pid='1234',should_fail=True)
    def test_other_device(self):self.check_install(model='Phone',should_fail=True)
    def test_disc_conflict(self):self.check_install(game='different',should_fail=True)
    def test_new_install(self):self.check_install()
    def test_update(self):self.check_install(game=e.SHA)
    def test_app_from_another_computer(self):
        def call(args,env=None):
            t=' '.join(map(str,args))
            if 'get-state' in t:return 'device'
            if 'ro.product.model' in t:return 'Quest 2'
            if 'pidof' in t:return ''
            if 'sha256sum' in t:return e.SHA+'  x'
            self.assertIn('install -r',t);raise RuntimeError('adb: failed to install: INSTALL_FAILED_UPDATE_INCOMPATIBLE: signatures do not match')
        with patch.object(e,'call',call),patch.object(e,'sha',lambda p:e.SHA),self.assertRaisesRegex(RuntimeError,'another computer'):e.install('adb','a.apk',Path('d.bin'))

class Mac(unittest.TestCase):
    """The Mac front end, with stand-ins for its dialogs and the build."""
    def run_it(self,answers,tools=None,build=None):
        import mac
        built=[];left=list(answers)
        with patch.object(mac,'ask',lambda script:left.pop(0)),patch.object(mac,'subprocess'),patch.object(e,'progress',e.progress),\
             patch.object(e,'tools',tools or (lambda:None)),patch.object(e,'build',build or (lambda *a:built.append(a))),\
             patch('sys.stdout',io.StringIO()),patch('sys.stderr',io.StringIO()) as err:
            return mac.main() or 0,built,err.getvalue()
    def test_builds_what_was_chosen(self):
        for button,usb in (('Build APK',False),('Build and install',True)):
            code,built,_=self.run_it(['/d/My disc.bin','/out here/',button])
            self.assertEqual((code,built),(0,[(Path('/d/My disc.bin').resolve(),Path('/out here').resolve(),usb)]))
    def test_cancelling_builds_nothing(self):
        for answers in ([None],['/d/a.bin',None],['/d/a.bin','/out',None]):self.assertEqual(self.run_it(answers)[:2],(0,[]))
    def test_missing_tools_are_named_before_any_question(self):
        def tools():raise RuntimeError('Missing build tool: clang')
        code,built,err=self.run_it([],tools);self.assertEqual((code,built),(1,[]));self.assertIn('clang',err)
    def test_a_stopped_build_says_why(self):
        def build(*a):raise RuntimeError('Native reference mismatch')
        code,_,err=self.run_it(['/d/a.bin','/out','Build APK'],build=build);self.assertEqual(code,1);self.assertIn('mismatch',err)

class Host(unittest.TestCase):
    """The macOS parts, with a stand-in for the system's Keychain tool."""
    def keychain(self,wrong=False):
        kept={}
        def security(*args,text=None):
            if args==('-i',):
                import shlex
                a=shlex.split(text);self.assertEqual(a[0],'add-generic-password');self.assertEqual(text.count('\n'),1)
                kept[a[a.index('-a')+1],a[a.index('-s')+1]]=a[a.index('-w')+1];return ''
            self.assertEqual(args[0],'find-generic-password')
            return ('x' if wrong else '')+kept[args[args.index('-a')+1],args[args.index('-s')+1]]+'\n'
        return kept,patch.multiple(h,WINDOWS=False,MAC=True,_security=security)
    def test_password_round_trip(self):
        kept,mac=self.keychain()
        with mac:
            locks=[h.keep_password(x) for x in ('ab12','cd34')]
            self.assertEqual([h.read_password(k) for k in locks],['ab12','cd34'])
        self.assertEqual(len(kept),2)
        for k in locks:self.assertNotIn(b'ab12',k)
    def test_password_not_kept_stops(self):
        with self.keychain(wrong=True)[1],self.assertRaisesRegex(RuntimeError,'did not keep'):h.keep_password('ab12')
    def test_password_is_not_on_the_command_line(self):
        seen=[]
        def run(args,**k):
            seen.append(args)
            class R:returncode=1;stdout='';stderr=''
            return R()
        with patch.multiple(h,WINDOWS=False,MAC=True),patch.object(h.subprocess,'run',run),self.assertRaisesRegex(RuntimeError,'Keychain'):h.keep_password('ab12')
        self.assertNotIn('ab12',' '.join(map(str,seen[0])))
    def test_other_systems_do_not_sign(self):
        with patch.multiple(h,WINDOWS=False,MAC=False),self.assertRaisesRegex(RuntimeError,'only available'):h.keep_password('ab12')
    def test_runtime_of_another_system(self):
        import ndk_runtime as n
        llvm=Path(self.id());lib=b'x'*888+bytes.fromhex('040000001400000003000000474e5500')
        good=lib+bytes.fromhex(n.BUILD_ID)+b'c'*(1292440-924);other=lib+b'o'*20+b'c'*(1292440-924)
        sha=lambda d:s.digest(d)
        with patch.object(h,'WINDOWS',False),patch.multiple(n,RUNTIME=sha(good),CODE=sha(good[:904]+good[924:])),patch.object(Path,'is_file',lambda p:True):
            with patch.object(n.subprocess,'check_output',lambda a:other):self.assertEqual(n.derive(llvm),good)
            for bad in (other[:-1]+b'd',other+b'c'):
                with patch.object(n.subprocess,'check_output',lambda a:bad),self.assertRaises(RuntimeError):n.derive(llvm)

if __name__=='__main__':unittest.main()
