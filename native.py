"""Run the locked native compile graph without CMake caches or prior object code."""
import concurrent.futures as pool, json, os, subprocess, sys, time
import host
from pathlib import Path
def run(source,dest,llvm,progress,incremental=False):
    source=source.resolve()
    dest=dest.resolve()
    dest.mkdir(exist_ok=incremental,parents=True)
    plan=json.loads((source/'plan.json').read_text())
    os.environ['SOURCE_DATE_EPOCH']=str(plan['epoch'])
    def tool(name):
        return str(llvm/(name+host.EXE))
    def expand(x):
        return x.replace('@llvm',llvm.parent.as_posix())
    def call(cmd):
        c=subprocess.run(cmd,cwd=source,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        if c.returncode:raise RuntimeError(c.stdout[-3000:] or f'{cmd[0]} exited {c.returncode}')
    jobs=plan['jobs']
    objects=[(dest/str(n)/(Path(p).name+'.o')).as_posix() for n,(_,p) in enumerate(jobs)]
    def compile_one(n):
        i,f=jobs[n]
        output=Path(objects[n])
        if incremental and output.is_file():return
        output.parent.mkdir(exist_ok=True)
        if f.endswith('_extracted_data.c'):
            call([tool('clang'),'--target=aarch64-none-linux-android30','-x','assembler','-c',f,'-o',str(output)])
            return
        call([tool('clang'),*(['--driver-mode=g++'] if f.endswith('.cpp') else []),*map(expand,plan['options'][i]),'-Wno-unknown-warning-option','-MMD','-MF',str(output.parent/'in.d'),'-o',str(output),'-c',f])
    cnt=min(8,max(2,(os.cpu_count() or 4)-2))
    with pool.ThreadPoolExecutor(cnt) as workers:
        futures=[workers.submit(compile_one,i) for i in range(len(jobs))]
        errors=[]
        for n,f in enumerate(pool.as_completed(futures),1):
            try:f.result()
            except Exception as e:
                errors.append(str(e))
                if len(errors)<6:print(str(e)[-1150:],flush=True)
            if n%20==0 or n==len(jobs):progress(10+int(51*n/len(jobs)),f'Native sources   {n} / {len(jobs)}')
        if errors:
            (dest/'errors.txt').write_text('\n'.join(errors),encoding='utf-8')
            raise RuntimeError(f'{len(errors)} native files failed. Check the compiler messages above.')
    def rsp(name,parts):
        p=dest/(name+'.rsp')
        p.write_text(' '.join('"'+k.replace("\\","/")+'"' for k in parts),encoding='utf-8')
        return '@'+str(p)
    def archive(name):
        lib=dest/name
        if lib.exists():lib.unlink()
        call([tool('llvm-ar'), 'rcs',str(lib),rsp(name,[objects[n] for n in plan['libs'][name]])])
        mapping='gen/'+name+'.renames'
        if (source/mapping).exists():
            call([tool('llvm-objcopy'),'--redefine-syms='+mapping,str(lib)])
    progress(62,'Building map, audio and renderer archives')
    with pool.ThreadPoolExecutor(4) as workers:list(workers.map(archive,plan['libs']))
    output=dest/'native.so'
    def link_arg(a):
        if a=='@result':return output.as_posix()
        if a.startswith('@obj'):return objects[int(a[4:])]
        if a.startswith('@lib'):return (dest/a[4:]).as_posix()
        return expand(a)
    progress(69,'Linking the native ARM64 library')
    call([tool('clang'),'--driver-mode=g++',rsp('link',map(link_arg,plan['link']))])
    # The compiler's name goes too: it differs between Windows and macOS, though the code it makes does not.
    call([tool('llvm-strip'),'--strip-unneeded','--remove-section=.comment',str(output),'-o',str(dest/'libmain.so')])
    return dest/'libmain.so'
if __name__=='__main__':
    run(*map(Path,sys.argv[1:4]),lambda n,x: print(n,x,flush=True),True)



