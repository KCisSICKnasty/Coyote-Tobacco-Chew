import re,json,hashlib,urllib.request,urllib.parse,zipfile
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]
STORAGE=Path('/mnt/f/Claude/backup/Coyote Tobacco Chew - Authorized Native Downloads')
APPROVED={95150:[408299,408300],93057:[408215,408296],106785:[408309,408310]}
keys=re.findall(r'[A-Za-z0-9+/=_-]{40,}',Path('/mnt/d/Claude/secrets/nexus-api-key.txt').read_text())
if len(keys)!=1:raise RuntimeError('Credential unavailable or ambiguous')
credential=keys[0]
def api(path):
    req=urllib.request.Request('https://api.nexusmods.com/v1/'+path,headers={'apikey':credential,'Application-Name':'kcissicknasty-codex','Application-Version':'1.0','Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=60) as stream:return json.load(stream)
results=[]
STORAGE.mkdir(parents=True,exist_ok=True)
for mid,ids in APPROVED.items():
    try:
        files={f['file_id']:f for f in api(f'games/fallout4/mods/{mid}/files.json')['files']}
        for fid in ids:
            f=files[fid];name=f['file_name'];size=f['size_in_bytes']
            if Path(name).name!=name or '\\' in name or size>10*1024*1024:raise RuntimeError('Unexpected file metadata')
            mirrors=api(f'games/fallout4/mods/{mid}/files/{fid}/download_link.json')
            uri=mirrors[0]['URI'];parsed=urllib.parse.urlsplit(uri)
            if parsed.scheme!='https' or not (parsed.hostname.endswith('.nexusmods.com') or parsed.hostname.endswith('.nexus-cdn.com')):raise RuntimeError('Unexpected download host')
            uri=urllib.parse.quote(uri,safe=':/?&=%')
            destination=STORAGE/name;partial=destination.with_name(destination.name+'.part')
            digest=hashlib.sha256();written=0
            req=urllib.request.Request(uri,headers={'User-Agent':'kcissicknasty-codex/1.0'})
            with urllib.request.urlopen(req,timeout=120) as stream,partial.open('wb') as out:
                for chunk in iter(lambda:stream.read(1024*1024),b''):
                    written+=len(chunk)
                    if written>size:raise RuntimeError('Download exceeds declared size')
                    digest.update(chunk);out.write(chunk)
            if written!=size:raise RuntimeError('Download size mismatch')
            partial.replace(destination)
            kind='source' if 'source' in f['name'].lower() else 'binary-reference'
            extracted=PROJECT/'source-mods'/str(mid)/kind
            if extracted.exists():raise RuntimeError('Extraction destination exists; archive retained')
            extracted.mkdir(parents=True)
            with zipfile.ZipFile(destination) as archive:
                members=archive.infolist()
                if sum(i.file_size for i in members)>100*1024*1024:raise RuntimeError('Unexpected extracted size')
                for member in members:
                    target=(extracted/member.filename).resolve()
                    if not target.is_relative_to(extracted.resolve()) or ((member.external_attr>>16)&0o170000)==0o120000:raise RuntimeError('Unsafe archive member')
                archive.extractall(extracted)
            item={'mod_id':mid,'file_id':fid,'name':name,'version':f['version'],'bytes':written,'sha256':digest.hexdigest(),'archive_path':str(destination),'extracted_path':str(extracted),'source_page':f'https://www.nexusmods.com/fallout4/mods/{mid}','permission':'psydel; upload/modify/assets with credit; no sale; DP allowed; page checked 2026-10-18','authorization':'KC explicitly authorized downloading open-permission native bug-fix mods in this chat','executed':False}
            results.append(item);print(json.dumps({'downloaded_mod':mid,'file_id':fid,'bytes':written,'kind':kind}),flush=True)
            (PROJECT/'research'/'authorized-downloads.json').write_text(json.dumps(results,indent=2))
    except urllib.error.HTTPError as error:
        print('Nexus request failed for mod',mid,'HTTP',error.code,flush=True)
    except Exception as error:
        print('Download stopped for mod',mid,'error type',type(error).__name__,flush=True)
print('VERIFIED DOWNLOADS',len(results),flush=True)
