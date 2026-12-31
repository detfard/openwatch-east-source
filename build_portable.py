"""Build OpenWatch with the portable toolchain: python build_portable.py SRC MINGW_BIN"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
src, mingw = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.environ["PATH"] = mingw + os.pathsep + os.environ["PATH"]
sys.path.insert(0, os.path.join(src, "tools"))
import build as b
b.go.go_env()
out = os.path.join(src, "build"); os.makedirs(out, exist_ok=True)
commit = "snapshot-1.0.8"
t = time.time(); ok = True
def show(name, r):
    global ok
    ok = b.emit(name, *r, commit) and ok
    print("  t=%.0fs" % (time.time() - t), flush=True)
with ThreadPoolExecutor(3) as ex:
    f = {"dll": ex.submit(b.build_dll_mingw, src, out, commit),
         "server-windows": ex.submit(b.build_server, src, out, commit, "windows"),
         "server-linux": ex.submit(b.build_server, src, out, commit, "linux")}
    for n in f: show(n, f[n].result())
if ok:
    show("compat", b.copy_server_compat(out))
    os.environ["CC"], os.environ["CXX"] = b.MINGW_CC, b.MINGW_CXX
    show("launcher", b.build_launcher(src, out, commit, f["dll"].result()[2]))
sys.exit(0 if ok else 1)
