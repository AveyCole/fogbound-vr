"""Reconstruct the opening geometry and texture pages using the verified US disc."""
import struct, re, hashlib
from pathlib import Path
def generate(disc,source):
    cab=source/'cab'
    text=(cab/'recipe.h').read_text(encoding='utf-8')
    def rows(name,cast=int):
        s=text.split(name+'[]',1)[1].split('};',1)[0]
        return [tuple(map(cast,v.split(','))) for v in re.findall(r'^\{([^{}]+)\},',s,re.M)]
    groups=rows('groupsD')
    spans=rows('spansD')
    runs=rows('runsD')
    layers=rows('layersD')
    axes=rows('axesD',float)
    # Only read blocks used by this recipe. Strip raw-sector headers and ECC.
    blocks=set()
    for a,n,_ in runs:blocks.update(range(a>>16,1+((a+20*n)>>16)))
    for group in groups:
        for a in group[:4]:blocks.update([a>>16,(a>>16)+1])
    for l,_ in layers:blocks.update([(l*2048)>>16,((l*2048)>>16)+1])
    buf=bytearray(800*65536)
    with disc.open('rb') as f:
        for n in sorted(blocks):
            f.seek(n*32*2352)
            raw=f.read(32*2352)
            if len(raw)!=32*2352:raise ValueError("Incomplete disc")
            buf[n*65536:(n+1)*65536]=b''.join(raw[x+24:x+2072] for x in range(0,len(raw),2352))
    def get(fmt,offset):
        return struct.unpack_from('<'+fmt,buf,offset)[0]
    pages=bytearray()
    for sector,index in layers:
        a=sector*2048
        data=a+8+get('I',a+8)
        w,h=get('H',data+8)*4,get('H',data+10)
        if get('I',a)!=16 or get('I',a+4)!=8 or not w or not h or 256%w or 256%h:
            raise ValueError('Unexpected disc texture format')
        pal=[]
        for p in struct.unpack_from('<16H',buf,a+20+index*32):
            pal.append(bytes([(p>>s&31)*255//31 for s in (0,5,10)]+[255 if p else 0]))
        pairs=[pal[x&15]+pal[x>>4] for x in range(256)]
        line=data+12
        tile=b''.join(b''.join(pairs[x] for x in buf[k:k+w//2])*(256//w) for k in range(line,line+w*h//2,w//2))
        pages.extend(tile*(256//h))
    window=pages[55*262144:56*262144]
    rnd=lambda n:(n+13)//26
    for i in range(27):
        a=72+rnd(2*i)+(2 if i==0 else 0)
        b=103+rnd(4*i)
        for x in range(256):
            if a<=x<b or b+2<=x<108+rnd(10*i) or 10+rnd(2*i)<=x<55+rnd(2*i):
                window[((168+i)*256+x)*4+3]=0
    pages.extend(window)
    mesh=bytearray()
    layer_iter=(layer for count,layer in spans for _ in range(count))
    for at,count,group in runs:
        m,cell,xy,z,base=groups[group]
        for a in range(at,at+20*count,20):
            layer=next(layer_iter)
            if len(mesh)==29628*24:mesh.extend((cab/'donor.bin').read_bytes())
            for i in ((0,1,2) if layer==-4 else (0,1,2,1,3,2)):
                v=buf[a+12+i]-base
                xyz=(*struct.unpack_from('<hh',buf,xy+4*v),get('h',z+2*v))
                delta=[]
                for t in range(3):
                    p=get('i',m+24+4*t)
                    if t!=1:p+=10240*get('b',cell+t//2)
                    for c in range(3):p+=get('h',m+4+6*t+2*c)*xyz[c]/4096.
                    delta.append(p/256.-axes[0][t])
                pos=[sum(delta[j]*axes[j+1][c] for j in range(3)) for c in range(3)]
                uv=a+(0,4,8,10)[i]
                mesh.extend(struct.pack('<6f',*pos,buf[uv],buf[uv+1],layer))
    for name,data in [('mesh',mesh),('pages',pages)]:
        if hashlib.sha256(data).hexdigest()!=(cab/(name+'.sha256')).read_text().strip():
            raise ValueError(f'Disc reconstruction mismatch ({name})')
        (cab/(name+'.bin')).write_bytes(data)

