from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parent
exe=root/'m32_native'
out=root/'results_m32_native.csv'
if not exe.exists():
    subprocess.run(['g++','-O3','-march=native','-std=c++17',str(root/'m32_native.cpp'),'-o',str(exe)],check=True)
subprocess.run([str(exe),str(out)],check=True)
print(out)
