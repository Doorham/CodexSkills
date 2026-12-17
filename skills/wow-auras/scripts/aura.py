"""Offline WA/FA v2 display codec. Only trusted addon libraries are executed."""
import argparse, json, math, re, sys, zlib
from pathlib import Path
try:
    from lupa.lua51 import LuaRuntime, lua_type
except ImportError:
    sys.exit("Install lupa in this Python environment: python -m pip install lupa")
L = LuaRuntime(encoding=None, max_memory=128*1024*1024)
LIMIT = 8*1024*1024
def check(ok, reason):
    if not ok:
        raise ValueError(reason)
def plain(v, depth=0):
    check(depth < 80, "excessive nesting")
    if lua_type(v) == 'table':
        ident = repr(v)
        check(ident not in seen, "shared or cyclic table, edit in game")
        seen.add(ident)
        obj = {}
        for k,x in v.items():
            if isinstance(k, bytes):
                key = k.decode()
                if key.startswith('@'): key = '@'+key
            else:
                check(type(k) is int and abs(k)<2**53, "unsupported Lua key")
                key = '@'+str(k)
            obj[key] = plain(x,depth+1)
        return obj
    if isinstance(v,bytes): return v.decode()
    check(type(v) in (int,float,bool) and math.isfinite(v),"unsupported value")
    return v
def table(v, depth=0):
    check(depth<80,"excessive nesting")
    if isinstance(v,dict):
        t=L.table()
        for k,x in v.items():
            if re.fullmatch(r'@(?:0|-?[1-9][0-9]*)',k):
                key=int(k[1:])
                check(abs(key)<2**53,"key out of range")
            else:
                check(not k.startswith('@') or k.startswith('@@'),"escape leading @ as @@")
                key=(k[1:] if k.startswith('@') else k).encode()
            t[key]=table(x,depth+1)
        return t
    if isinstance(v,str): return v.encode()
    check(type(v) in (int,float,bool) and math.isfinite(v) and
          (type(v)!=int or abs(v)<2**53),"use objects with @1 keys, no arrays/null or unsafe integers")
    return v
def unique(items):
    d=dict(items)
    check(len(d)==len(items),"duplicate JSON keys")
    return d
def validate(o):
    check(isinstance(o,dict) and o.get("m")=="d" and type(o.get("v")) is int,
          "expected a display envelope with m=d and numeric v")
    c=o.get("c",{})
    check(isinstance(c,dict) and set(c)=={'@'+str(i+1) for i in range(len(c))},"invalid child indices")
    for d in [o.get("d"),*c.values()]:
        check(isinstance(d,dict) and all(isinstance(d.get(k),str) and d[k].strip()
              for k in ('id','regionType')),"missing display id or regionType")
def decode(raw):
    match=re.fullmatch(rb'!(?:WA|FA):2!([a-zA-Z0-9()]+)',raw.strip())
    check(match,"expected exactly one !WA:2! or !FA:2! print string")
    compressed=D.DecodeForPrint(D,match[1])
    check(compressed and D.EncodeForPrint(D,compressed)==match[1],"bad print encoding")
    z=zlib.decompressobj(-15)
    data=z.decompress(compressed,LIMIT+1)
    check(z.eof and not z.unused_data and len(data)<=LIMIT,"truncated, trailing or oversized data")
    result=S.Deserialize(S,data)
    check(isinstance(result,tuple) and len(result)==2 and result[0] is True,"invalid serialization")
    seen.clear()
    obj=plain(result[1])
    validate(obj)
    return obj
def main():
    global S,D,seen
    seen=set()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['decode','encode','function','body','expression'])
    p.add_argument('source',type=Path)
    p.add_argument('--addon',type=Path,help='trusted addon directory containing Libs')
    p.add_argument('-o',type=Path,help='new output file')
    a=p.parse_args()
    check(a.source.stat().st_size<=LIMIT,"input exceeds 8 MiB")
    raw=a.source.read_text(encoding='utf-8-sig').encode()
    if a.mode in ('function','body','expression'):
        if a.mode=='function':
            check(re.match(rb'\s*function\s*\(',raw),"expected anonymous function")
        source=b'local function f(...)\n'+raw+b'\nend' if a.mode=='body' else b'return '+raw
        result=L.eval(b'function(s) local f,e=loadstring(s,"aura"); return e end')(source)
        check(result is None,result)
        print("Lua 5.1 syntax OK (not executed)")
        return
    check(a.addon and a.o,"provide --addon and -o")
    def lib(name):
        return L.execute((a.addon/'Libs'/name/(name+'.lua')).read_bytes().removeprefix(b'\xef\xbb\xbf'))
    S,D=lib('LibSerialize'),lib('LibDeflate')
    if a.mode=='decode':
        obj=decode(raw)
        output=json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)
    else:
        obj=json.loads(raw,object_pairs_hook=unique)
        validate(obj)
        data=S.Serialize(S,table(obj))
        check(len(data)<=LIMIT,"serialized payload too large")
        output='!WA:2!'+D.EncodeForPrint(D,D.CompressDeflate(D,data)[0]).decode()
        check(len(output)<=LIMIT,"output too large")
        check(equivalent(obj,decode(output.encode())), "round trip mismatch")
    with a.o.open('x',encoding='utf-8') as out: out.write(output)
    print("OK",ascii(obj['d']['id']),len(obj.get('c',{})),"children")
def equivalent(a,b):
    if isinstance(a,dict):
        return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(a[k],b[k]) for k in a)
    return (type(a)==type(b) or {type(a),type(b)}=={int,float}) and a==b
if __name__=='__main__':
    try: main()
    except Exception as e: sys.exit("Error: "+str(e))


