import hashlib,json,struct,sys,zlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'MERGEnasty'/'src'))
from mergenasty.esp.binary import load_plugin

PROJECT=Path(__file__).resolve().parents[1]
SOURCES=['PerceptionBugFix.esp','PA_rad_res_fix.esp','radiation_overhaul_compatibility_patch.esp','ChemistMysteriousSerum.esp']
def summarize(record):
    edid=record.find(b'EDID')
    return {'type':record.type.decode(),'form_id':f'{record.form_id:08X}','editor_id':edid.rstrip(b'\x00').decode('utf-8',errors='replace') if edid else '', 'fields':[{'type':s.code.decode(),'size':len(s.data),'hex':s.data.hex()} for s in record.subrecords if s.code in {b'DATA',b'KWDA',b'EFID',b'EFIT',b'CTDA'}]}
def vanilla_records(path,wanted):
    found={}
    with path.open('rb') as stream:
        end=path.stat().st_size
        while stream.tell()<end:
            pos=stream.tell();header=stream.read(24)
            if len(header)!=24:raise ValueError('Truncated record/group header')
            code,size=struct.unpack_from('<4sI',header)
            if code==b'GRUP':
                if size<24 or pos+size>end:raise ValueError('Invalid group size')
                if header[8:12] not in {b'MGEF',b'SPEL'}:stream.seek(pos+size)
                continue
            flags,fid=struct.unpack_from('<II',header,8)
            if size>128*1024*1024 or stream.tell()+size>end:raise ValueError('Invalid record size')
            if fid not in wanted:stream.seek(size,1);continue
            data=stream.read(size)
            if flags&0x40000:
                expected=struct.unpack_from('<I',data)[0]
                if expected>128*1024*1024:raise ValueError('Oversized compressed record')
                data=zlib.decompress(data[4:])
                if len(data)!=expected:raise ValueError('Compressed size mismatch')
            fields=[];off=0;extended=None
            while off<len(data):
                if len(data)-off<6:raise ValueError('Truncated subrecord')
                sub,n=struct.unpack_from('<4sH',data,off);off+=6
                if sub==b'XXXX':
                    if n!=4 or off+4>len(data):raise ValueError('Invalid XXXX')
                    extended=struct.unpack_from('<I',data,off)[0];off+=4;continue
                length=extended if extended is not None else n;extended=None
                if off+length>len(data):raise ValueError('Subrecord exceeds record')
                body=data[off:off+length];off+=length
                if sub in {b'EDID',b'DATA',b'KWDA',b'EFID',b'EFIT',b'CTDA'}:fields.append({'type':sub.decode(),'size':length,'hex':body.hex()})
            found[f'{fid:08X}']={'type':code.decode(),'form_id':f'{fid:08X}','fields':fields}
    return found
report={'author':'kcissicknasty','status':'Read-only evidence audit; no native fixes installed','sources':[]}
wanted={0x0006D2E3,0x00130DBE}
for name in SOURCES:
    path=ROOT/'necessity'/name
    if not path.exists():continue
    raw=path.read_bytes();plugin=load_plugin(raw,name)
    records=[summarize(r) for r in plugin.iter_records()]
    wanted.update(int(r['form_id'],16) for r in records if int(r['form_id'],16)<0x01000000)
    report['sources'].append({'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'masters':plugin.masters,'records':records})
base=Path('/mnt/d/SteamLibrary/steamapps/common/Fallout 4/Data/Fallout4.esm')
if not base.exists():base=Path('D:/SteamLibrary/steamapps/common/Fallout 4/Data/Fallout4.esm')
if base.exists():report['vanilla_records']=vanilla_records(base,wanted)
else:report['vanilla_status']='Base-game master not found at known path; baseline comparison pending'
out=PROJECT/'research'/'necessity-binary-audit.json'
out.write_text(json.dumps(report,indent=2))
print(json.dumps({'source_plugins':len(report['sources']),'vanilla_records':len(report.get('vanilla_records',{})),'report':str(out)}))
