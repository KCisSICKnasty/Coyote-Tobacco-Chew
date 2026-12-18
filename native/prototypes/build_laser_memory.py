import hashlib
import subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
llvm=root.parents[2]/'F4SE-Vibe/BethesdaGhidraScripts-git/tools/llvm/bin'
checks={'clang-cl.exe':'57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c','lld-link.exe':'6590ac0122cd5e11fcd05cc9cd5b7ad01cb89961487b9b81c4330fb59abcb5d9'}
for name,sha in checks.items():
    if hashlib.sha256((llvm/name).read_bytes()).hexdigest()!=sha:raise ValueError('Tool hash mismatch')
out=root/'build';out.mkdir(exist_ok=True)
def win(path):
    s=str(path.resolve());return s[5].upper()+':'+s[6:].replace('/','\\')
commands=[[str(llvm/'clang-cl.exe'),'/nologo','/c','/std:c++20','/W4','/WX','/O2','/GS-','/GR-','/Zl','/clang:-ffreestanding','/clang:-fno-builtin',win(root/'laser_memory_exports.cpp'),'/Fo'+win(out/'laser-memory.obj')],[str(llvm/'lld-link.exe'),'/dll','/noentry','/nodefaultlib','/machine:x64','/dynamicbase','/highentropyva','/nxcompat','/opt:ref','/Brepro','/out:'+win(out/'laser-memory-tests.dll'),win(out/'laser-memory.obj'),win(root.parent/'build/ae240-development/kernel32.lib')]]
for command in commands:subprocess.run(command,check=True)
subprocess.run(['/mnt/c/Users/User/AppData/Local/Programs/Python/Python311/python.exe',win(root/'test_laser_memory_windows.py')],check=True)
