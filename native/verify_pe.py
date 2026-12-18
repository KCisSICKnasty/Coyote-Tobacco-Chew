from pathlib import Path
import struct,json,hashlib
root=Path(__file__).resolve().parent
p=root/'build/ae240-development/coyotetobaccochew.dll'
d=p.read_bytes();pe=struct.unpack_from('<I',d,60)[0];machine,n=struct.unpack_from('<HH',d,pe+4);optional_size=struct.unpack_from('<H',d,pe+20)[0];opt=pe+24
assert machine==0x8664 and struct.unpack_from('<H',d,opt)[0]==0x20B
sections=[]
for i in range(n):
 o=opt+optional_size+i*40;name=d[o:o+8].split(b'\0')[0].decode();vs,va,rs,raw=struct.unpack_from('<IIII',d,o+8);sections.append((name,va,max(vs,rs),raw,rs))
def offset(rva):
 for name,va,size,raw,rs in sections:
  if va<=rva<va+rs:return raw+rva-va
 raise ValueError(hex(rva))
def string(rva):
 o=offset(rva);return d[o:d.index(0,o)].decode()
export_rva,export_size=struct.unpack_from('<II',d,opt+112);e=offset(export_rva);count=struct.unpack_from('<I',d,e+24)[0];names=offset(struct.unpack_from('<I',d,e+32)[0]);exports=[string(struct.unpack_from('<I',d,names+4*i)[0]) for i in range(count)]
assert set(exports)=={'F4SEPlugin_Query','F4SEPlugin_Load','F4SEPlugin_Version'}
imports={};import_rva=struct.unpack_from('<I',d,opt+120)[0];o=offset(import_rva)
while any(d[o:o+20]):
 thunk,_,_,name,iat=struct.unpack_from('<IIIII',d,o);dll=string(name);functions=[];t=offset(thunk or iat)
 while True:
  value=struct.unpack_from('<Q',d,t)[0]
  if not value:break
  assert value>>63==0
  functions.append(string(value+2));t+=8
 imports[dll]=functions;o+=20
assert set(k.lower() for k in imports)=={'kernel32.dll'}
flags=struct.unpack_from('<H',d,opt+70)[0]
assert flags&0x160==0x160
assert struct.unpack_from('<I',d,opt+16)[0]==0
report={'status':'passed','sha256':hashlib.sha256(d).hexdigest(),'machine':'AMD64','format':'PE32+','exports':exports,'imports':imports,'security':['ASLR','HighEntropyVA','DEP'],'entrypoint':0,'scope':'static binary audit; no game/runtime correctness claim'}
(root/'build/ae240-development/pe-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
