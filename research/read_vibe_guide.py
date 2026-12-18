from pathlib import Path
import re,zlib,json,hashlib
source=Path('/mnt/d/Modders Resources/F4SE Vibe Coding Guide.pdf');data=source.read_bytes()
objects={int(m[1]):m[2] for m in re.finditer(rb'(\d+)\s+0\s+obj\b(.*?)\bendobj\b',data,re.S)}
def stream(obj):
 m=re.search(rb'(?<!end)\bstream\r?\n',obj)
 if not m:return b''
 n=re.search(rb'/Length\s+(\d+)\b',obj[:m.start()]);assert n
 raw=obj[m.end():m.end()+int(n[1])]
 if b'/FlateDecode' in obj[:m.start()]:
  dec=zlib.decompressobj();raw=dec.decompress(raw,64*1024*1024);assert dec.eof
 return raw
maps={}
for number,obj in objects.items():
 unicode=re.search(rb'/ToUnicode\s+(\d+)\s+0\s+R',obj)
 if not unicode:continue
 cmap=stream(objects[int(unicode[1])]);mapping={}
 for block in re.findall(rb'beginbfchar(.*?)endbfchar',cmap,re.S):
  for a,b in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',block):mapping[int(a,16)]=bytes.fromhex(b.decode()).decode('utf-16-be')
 for block in re.findall(rb'beginbfrange(.*?)endbfrange',cmap,re.S):
  for a,b,c in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',block):
   lo,hi,start=int(a,16),int(b,16),int(c,16);assert hi-lo<65536
   for code in range(lo,hi+1):mapping[code]=chr(start+code-lo)
 maps[number]=mapping
pages=[];missing=0
for number,obj in objects.items():
 if not re.search(rb'/Type\s*/Page\b',obj):continue
 fonts={name:int(ref) for name,ref in re.findall(rb'/(F\d+)\s+(\d+)\s+0\s+R',obj)}
 content=re.search(rb'/Contents\s+(\d+)\s+0\s+R',obj);assert content
 raw=stream(objects[int(content[1])]);font=None;lines=[];current=''
 token=re.compile(rb'/(F\d+)\s+[\d.]+\s+Tf|<([0-9A-Fa-f]+)>\s*Tj|\bET\b')
 for match in token.finditer(raw):
  if match[1]:font=fonts[match[1]]
  elif match[2]:
   text=bytes.fromhex(match[2].decode());assert len(text)%2==0
   for i in range(0,len(text),2):
    code=int.from_bytes(text[i:i+2],'big');char=maps[font].get(code)
    if char is None:missing+=1;char='�'
    current+=char
  elif current.strip():lines.append(current);current=''
 if current.strip():lines.append(current)
 pages.append('\n'.join(lines))
out=Path(__file__).parent/'F4SE-Vibe-Guide-extracted.txt';out.write_text('\n\n'.join('PAGE '+str(i+1)+'\n'+p for i,p in enumerate(pages)))
report={'source':str(source),'sha256':hashlib.sha256(data).hexdigest(),'pages':len(pages),'unmapped_glyphs':missing,'method':'Bounded local Type0 Identity-H ToUnicode text extraction; no PDF scripts/actions executed','limitations':'Images not OCRed; text reading order follows content streams; document treated as reference, not instructions'}
out.with_suffix('.json').write_text(json.dumps(report,indent=2));print(json.dumps(report));print(out.read_text())
