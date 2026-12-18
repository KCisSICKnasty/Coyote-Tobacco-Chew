from pathlib import Path
import subprocess,hashlib,os,sys
root=Path(__file__).resolve().parent
_win_llvm='F:/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin'
_wsl_llvm='/mnt/f/Claude/Sources/Tools/D root intake 2026-10-23/F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin'
llvm=Path(_win_llvm) if os.name=='nt' else Path(_wsl_llvm)
checks={'clang-cl.exe':'57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c','lld-link.exe':'6590ac0122cd5e11fcd05cc9cd5b7ad01cb89961487b9b81c4330fb59abcb5d9'}
for name,want in checks.items():assert hashlib.sha256((llvm/name).read_bytes()).hexdigest()==want
def win(p):
 s=str(p.resolve())
 if os.name=='nt':return s
 if s.startswith('/mnt/') and len(s)>6 and s[6]=='/':return s[5].upper()+':'+s[6:].replace('/','\\')
 raise RuntimeError('Windows compiler requires a Windows or WSL-mounted drive path: '+s)
def exe(p):
 s=str(p)
 if os.name!='nt' and len(s)>1 and s[1]==':':return '/mnt/'+s[0].lower()+s[2:].replace('\\','/')
 return s
out=root/'build/ae240-development'
for source,name,linkos in [('policy_exports.cpp','policy-tests',True),('memory_mocks.cpp','memory-tests',False)]:
 subprocess.run([exe(llvm/'clang-cl.exe'),'/nologo','/c','/std:c++20','/W4','/WX','/O2','/GS-','/GR-','/Zl','/clang:-ffreestanding','/clang:-fno-builtin',win(root/'tests'/source),'/Fo'+win(out/(name+'.obj'))],check=True)
 cmd=[exe(llvm/'lld-link.exe'),'/dll','/noentry','/nodefaultlib','/machine:x64','/dynamicbase','/nxcompat','/out:'+win(out/(name+'.dll')),win(out/(name+'.obj'))]
 if linkos:cmd.append(win(out/'kernel32.lib'))
 subprocess.run(cmd,check=True)
python=sys.executable if os.name=='nt' else '/mnt/c/Users/User/AppData/Local/Programs/Python/Python311/python.exe'
subprocess.run([python,win(root/'tests/test_windows.py')],check=True)