"""Helpers that keep each file's line-ending convention when editing from Linux or macOS.

Most tracked text files are CRLF and .gitattributes turns conversion off, so a plain read_text /
write_text round trip silently rewrites a whole file as LF. Use read, write and patch from here,
or an editor that preserves line endings. The Go files, the generated Lua data and the *_refs.json
files are LF; `git ls-files --eol` shows which is which."""
from pathlib import Path
import subprocess
def read(path):
    raw=Path(path).read_bytes()
    return raw.decode('utf-8').replace('\r\n','\n')
def write(path,text,crlf=None):
    p=Path(path)
    if crlf is None:
        crlf=b'\r\n' in p.read_bytes() if p.exists() else True
    text=text.replace('\r\n','\n')
    if crlf:text=text.replace('\n','\r\n')
    p.write_bytes(text.encode('utf-8'))
def patch(path,*pairs,count=1):
    s=read(path)
    for old,new in pairs:
        assert s.count(old)==count,(path,old[:80],s.count(old))
        s=s.replace(old,new)
    write(path,s)
