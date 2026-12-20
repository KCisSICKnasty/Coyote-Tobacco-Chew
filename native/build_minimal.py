from pathlib import Path
import hashlib,json,subprocess,os
root=Path(__file__).resolve().parent
llvm=Path('F:/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin' if os.name=='nt' else '/mnt/f/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin')
checks={'clang-cl.exe':'57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c','lld-link.exe':'6590ac0122cd5e11fcd05cc9cd5b7ad01cb89961487b9b81c4330fb59abcb5d9'}
for name,want in checks.items():
 got=hashlib.sha256((llvm/name).read_bytes()).hexdigest()
 if got!=want:raise RuntimeError('Installed tool provenance mismatch: '+name)
def win(p):
 p=str(p.resolve())
 if os.name=='nt':return p
 return p[5].upper()+':'+p[6:].replace('/','\\')
out=root/'build/ae240-development';out.mkdir(parents=True,exist_ok=True)
imports=['GetModuleHandleW','GetModuleHandleExW','GetModuleFileNameW','GetPrivateProfileIntW','GetCurrentProcess','K32GetModuleInformation','VirtualQuery','VirtualProtect','FlushInstructionCache','CreateFileW','WriteFile','CloseHandle','GetFileSizeEx','CreateFileMappingW','MapViewOfFile','UnmapViewOfFile']
(out/'kernel32.def').write_text('LIBRARY KERNEL32.dll\nEXPORTS\n'+'\n'.join(imports)+'\n')
commands=[
 [str(llvm/'lld-link.exe'),'/lib','/machine:x64','/def:'+win(out/'kernel32.def'),'/out:'+win(out/'kernel32.lib')],
 [str(llvm/'clang-cl.exe'),'/nologo','/c','/std:c++20','/W4','/WX','/O2','/GS-','/GR-','/Zl','/clang:-ffreestanding','/clang:-fno-builtin',win(root/'minimal/plugin.cpp'),'/Fo'+win(out/'plugin.obj')],
 [str(llvm/'lld-link.exe'),'/dll','/noentry','/nodefaultlib','/machine:x64','/dynamicbase','/highentropyva','/nxcompat','/opt:ref','/opt:icf','/Brepro','/out:'+win(out/'coyotetobaccochew.dll'),win(out/'plugin.obj'),win(out/'kernel32.lib')]
]
logs=[]
for command in commands:
 result=subprocess.run(command,capture_output=True,text=True)
 logs.append({'command':command,'returncode':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
 (out/'build-log.json').write_text(json.dumps(logs,indent=2))
 print(result.stdout+result.stderr,end='',flush=True)
 if result.returncode:raise SystemExit(result.returncode)
dll=out/'coyotetobaccochew.dll'
plan=json.loads((root/'build/record-fixes-plan.json').read_text())
(out/'coyotetobaccochew.ini').write_text('[General]\nEnabled=1\n\n[Fixes]\n' + '\n'.join(m+'=0' for m in ['InWaterPickup','LaserMusketNeverEnding','QuestMarkerLimitFix','HUDMessages']) + '\n\n[RecordFixes]\n' + '\n'.join('%s=0'%g['key'] for g in plan['groups']) + '\n')
manifest={'status':'compiled-development-only','runtimes':{'1.10.163.0':['InWaterPickup','HUDMessages'],'1.10.984.0':['InWaterPickup','LaserMusketNeverEnding','QuestMarkerLimitFix','HUDMessages'],'1.11.221.0':['InWaterPickup','LaserMusketNeverEnding','QuestMarkerLimitFix','HUDMessages','RecordFixes'],'1.11.240.0':['InWaterPickup','LaserMusketNeverEnding','QuestMarkerLimitFix','HUDMessages','RecordFixes']},'skipped_with_log':['other runtimes','OG LaserMusketNeverEnding/QuestMarkerLimitFix/RecordFixes','NG RecordFixes'],'sha256':hashlib.sha256(dll.read_bytes()).hexdigest(),'bytes':dll.stat().st_size,'tool_sha256':checks,'downloads':0,'runtime_dependencies':['F4SE for the running game version','Runtime Database (Nexus 108394): Data/F4SE/Plugins/f4rd-runtime.bin','Windows system KERNEL32.dll'],'modules':['InWaterPickup OG/NG/AE221/AE240 (disabled by default)','LaserMusketNeverEnding NG/AE221/AE240 (disabled by default)','QuestMarkerLimitFix NG/AE221/AE240 (disabled by default)','HUDMessages OG/NG/AE221/AE240 via Runtime Database IDs (disabled by default)','RecordFixes %d groups / %d ops (AE221/AE240)'%(len(plan['groups']),len(plan['ops']))],'not_included':['Poison data prototype','Piper recovery','Runtime Database pattern resolution for versions without known RVAs','Full plugin limit lift: the FormID namespace is fully allocated, see research/FULL-PLUGIN-LIMIT-VERDICT-2026-12-12.md'],'game_tested':False,'installed':False}
(out/'build-manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest),flush=True)
