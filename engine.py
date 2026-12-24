"""Build Fogbound from the player's own disc, the public source and this project's files."""
import argparse, ctypes as ct, hashlib, os, secrets, shutil, subprocess, sys, tempfile, time, json, zipfile
from pathlib import Path
import native,scene,source as sources
HERE=Path(__file__).resolve().parent
LOCAL=Path(os.environ['LOCALAPPDATA'])/'Fogbound Builder'
APP='com.aveycole.fogboundlocal'
SIZE=616494480
SHA='cf975c962d8ecd7b57ed43127fb5ce41a693c713ae4917c14e79dabde5250794'
def require(cond,msg):
    if not cond:raise RuntimeError(msg)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for data in iter(lambda:f.read(1048576),b''):h.update(data)
    return h.hexdigest()
def progress(n,text):
    print(f'PROGRESS {n} {text}',flush=True)
def call(args,env=None):
    result=subprocess.run(args,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:raise RuntimeError((result.stderr or result.stdout or 'Tool error')[-1500:])
    return result.stdout
class Blob(ct.Structure):
    _fields_=[('size',ct.c_uint32),('buf',ct.c_void_p)]
def protect(value,encrypt):
    src=ct.create_string_buffer(value)
    dst=Blob()
    fn=ct.windll.crypt32.CryptProtectData if encrypt else ct.windll.crypt32.CryptUnprotectData
    if not fn(ct.byref(Blob(len(value),ct.addressof(src))),None,None,None,None,1,ct.byref(dst)):
        raise RuntimeError('Windows could not access your local signing identity.')
    try:return ct.string_at(dst.buf,dst.size)
    finally:ct.windll.kernel32.LocalFree(ct.c_void_p(dst.buf))
def sign(jdk,bt,apk,output):
    # Dedicated random local signing key, with password protected for this Windows user.
    store=LOCAL/'signing'
    ks=store/'local.p12'
    lock=store/'identity.dpapi'
    env=os.environ.copy()
    if not store.exists():
        new=Path(tempfile.mkdtemp(prefix='identity-',dir=LOCAL))
        secret=secrets.token_hex(30)
        env['FOG_LOCAL_PASS']=secret
        call([jdk/'bin/keytool.exe','-genkeypair','-storetype','PKCS12','-keystore',new/ks.name,'-alias','local','-keyalg','RSA','-keysize','3072','-validity','12000','-dname','CN=Fogbound Local','-storepass:env','FOG_LOCAL_PASS','-noprompt'],env)
        (new/lock.name).write_bytes(protect(secret.encode(),True))
        new.rename(store)
    require(ks.exists() and lock.exists(),'Incomplete signing identity. Restore your local key folder before rebuilding.')
    env['FOG_LOCAL_PASS']=protect(lock.read_bytes(),False).decode()
    jar=[jdk/'bin/java.exe','-jar',bt/'lib/apksigner.jar']
    call(jar+['sign','--ks',ks,'--ks-key-alias','local','--ks-pass','env:FOG_LOCAL_PASS','--v4-signing-enabled','false','--out',output,apk],env)
    report=call(jar+['verify','--verbose','--print-certs',output])
    call([bt/'zipalign.exe','-c','-P','16','4',output])
    return next(x.split(': ',1)[1] for x in report.splitlines() if 'certificate SHA-256 digest:' in x)
def install(adb,apk,disc):
    def usb(*args):return call([adb,'-d',*args]).strip()
    def shell(s):return usb('shell',s)
    require(usb('get-state')=='device' and 'quest' in shell('getprop ro.product.model').lower(),'Connect one authorized Quest by USB.')
    require(not shell('pidof '+APP+' || true'),'Fogbound XR Local is running. Close it first. APK saved.')
    remote='/sdcard/Android/data/'+APP+'/files/gamedata'
    dst=remote+'/Silent Hill (USA).bin'
    status=shell(f"if [ -e '{dst}' ]; then sha256sum '{dst}'; else echo absent; fi")
    require(status=='absent' or status.split()[0]==SHA,'Existing disc differs. No application or data has been replaced.')
    require(sha(disc)==SHA,'Input changed since validation.')
    progress(94,'Installing the separate USB package')
    require('Success' in usb('install','-r',apk),'Android did not confirm installation. APK saved.')
    require(shell('pm path '+APP).startswith('package:'),'Package registration failed.')
    if status=='absent':
        progress(96,'Copying and verifying your game disc')
        shell(f"mkdir -p '{remote}'")
        tmp=remote+'/incoming-'+secrets.token_hex(8)
        try:
            usb('push',disc,tmp)
            require(shell(f"sha256sum '{tmp}'").split()[0]==SHA,'USB disc verification failed.')
            shell(f"mv -n '{tmp}' '{dst}'")
        finally:shell(f"rm -f '{tmp}'")
    require(shell(f"sha256sum '{dst}'").split()[0]==SHA,'Quest disc verification failed.')
    print('Verified the separate installation and disc. No launch requested.')
def settings():
    file=HERE/'local.json'
    return json.loads(file.read_text(encoding='utf-8-sig')) if file.is_file() else {}
def tools():
    cfg=settings()
    sdk=Path(cfg.get('sdk') or os.getenv('ANDROID_HOME') or os.getenv('ANDROID_SDK_ROOT') or LOCAL.parent/'Android/Sdk')
    studio=Path(os.getenv('ProgramFiles') or 'C:/Program Files')/'Android/Android Studio/jbr'
    jdk=Path(cfg.get('jdk') or (studio if studio.is_dir() else os.getenv('JAVA_HOME') or HERE/'jdk'))
    bt=sdk/'build-tools/36.0.0'
    llvm=sdk/'ndk/27.2.12479018/toolchains/llvm/prebuilt/windows-x86_64/bin'
    for f in [jdk/'bin/keytool.exe',jdk/'bin/javac.exe',jdk/'bin/java.exe',sdk/'platforms/android-36/android.jar',llvm/'clang.exe',llvm/'llvm-objcopy.exe',bt/'lib/apksigner.jar',bt/'zipalign.exe',bt/'aapt2.exe']:
        require(f.is_file(),'Missing build tool: '+str(f)+'  See "Before you start" in README.md.')
    return sdk,jdk,bt,llvm
def build(disc,output,usb,check=False,unsigned=False,opener=None):
    progress(1,'Verifying the original US disc')
    require(disc.is_file() and disc.suffix.lower()=='.bin' and disc.stat().st_size==SIZE and sha(disc)==SHA,'Please select the unmodified US PlayStation BIN for SLUS-00707.')
    if check:
        require(not usb,'Cannot install in verification mode.')
        progress(100,'US disc verified. No APK created.')
        return
    require(not (usb and unsigned),'An unsigned build cannot be installed.')
    config=json.loads((HERE/'reference.json').read_text(encoding='utf-8-sig'))
    name=config['version']
    require(name.isascii() and name.replace('-','').replace('_','').isalnum(),'Invalid version.')
    sdk,jdk,bt,llvm=tools()
    require(not usb or (sdk/'platform-tools/adb.exe').is_file(),'Installing by USB needs Android SDK Platform-Tools. See "Before you start" in README.md.')
    # Work files and downloads can go on another drive. The signing key always stays in LOCAL.
    home=Path(settings().get('work') or LOCAL)
    require(home.is_absolute(),'The work folder in local.json must be a full path.')
    for folder in (output,home,LOCAL):folder.mkdir(exist_ok=True,parents=True)
    os.environ['TEMP']=os.environ['TMP']=str(home)
    require(shutil.disk_usage(home).free>2000*1024**2 and shutil.disk_usage(output).free>128*1024**2,'Not enough free space. The build needs about 2 GB.')
    progress(3,'Getting the public source')
    archives=sources.fetch(home/'public-source',lambda text:progress(3,text),*([opener] if opener else []))
    with tempfile.TemporaryDirectory(dir=home,prefix='compile-') as wd:
        work=Path(wd)
        source=work/'source'
        progress(5,'Combining the public source with Fogbound')
        sources.assemble(HERE/'fogbound-source.zip',config['package'],archives,source)
        import ndk_runtime
        ndk_runtime.materialize(source,llvm)
        progress(8,'Reconstructing scene geometry and textures from disc')
        scene.generate(disc,source)
        import disc_maps
        progress(9,'Rebuilding 43 map tables from the disc')
        disc_maps.generate(disc,source)
        so=native.run(source,work/'objects',llvm,progress)
        progress(73,'Comparing all native bytes except the linker ID')
        data=so.read_bytes()
        require(data[0x340:0x350]==bytes.fromhex('040000001400000003000000474e5500') and hashlib.sha256(data[:0x350]+bytes(20)+data[0x364:]).hexdigest()==config['native'],'Native reference mismatch. No signing or installation performed.')
        progress(78,'Assembling the isolated Android application')
        shutil.copyfile(HERE/'android.py',source/'pack/android.py')
        print(call([sys.executable,'-B',source/'pack/android.py','--work',work/'apk','--native',so,'--sdk',sdk,'--jdk',jdk]))
        if unsigned:
            stamp=output/('Fogbound-XR-'+name+'-UNSIGNED-'+time.strftime('%Y%m%d-%H%M%S')+'.apk')
            with stamp.open('xb') as dst,(work/'apk/unsigned.apk').open('rb') as src:shutil.copyfileobj(src,dst)
            progress(100,'Unsigned test build ready. It cannot be installed.')
            print('Saved '+str(stamp),flush=True)
            return
        progress(86,'Signing with your private local identity')
        temp=work/'result.apk'
        cert=sign(jdk,bt,work/'apk/unsigned.apk',temp)
        with zipfile.ZipFile(temp) as z:
            require(z.testzip() is None and z.read('lib/arm64-v8a/libmain.so')==data,'Final native verification failed.')
        require(("package: name='"+APP+"'") in call([bt/'aapt2.exe','dump','badging',temp]),'Wrong final package identity.')
        result=output/('Fogbound-XR-'+name+'-'+time.strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)+'.apk')
        with result.open('xb') as dst,temp.open('rb') as src:shutil.copyfileobj(src,dst)
        require(sha(result)==sha(temp),'Output verification failed.')
        result.with_suffix('.json').write_text(json.dumps(dict(**config,apk_sha256=sha(result),disc_sha256=SHA,libmain_sha256=sha(so),signer_sha256=cert,application=APP,native_match_except_build_id=True),indent=2))
        progress(92,'APK verified')
        print('Saved '+str(result),flush=True)
    if usb:install(sdk/'platform-tools/adb.exe',result,disc)
    progress(100,'Installed and closed' if usb else 'Signed APK ready')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--disc',type=Path,required=True)
    ap.add_argument('--output',type=Path,default=LOCAL/'Builds')
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--install',action='store_true')
    ap.add_argument('--unsigned',action='store_true',help='test the build without creating or using a signing key')
    args=ap.parse_args()
    try:build(args.disc.resolve(),args.output.resolve(),args.install,args.check,args.unsigned)
    except Exception as e:
        print('Build stopped: '+str(e),file=sys.stderr,flush=True)
        sys.exit(1)


