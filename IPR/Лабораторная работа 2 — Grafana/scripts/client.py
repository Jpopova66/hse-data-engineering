import base64,json,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; E=ROOT/"evidence"; X=ROOT/"exports"
ENV=dict(line.split("=",1)for line in (ROOT/".env").read_text("utf-8-sig").splitlines()if "="in line and not line.startswith("#"))
BASE="http://127.0.0.1:3001"
def api(path,method="GET",body=None,headers=None,password=None):
 h={"Authorization":"Basic "+base64.b64encode(("admin:"+(password or ENV["GRAFANA_ADMIN_PASSWORD"])).encode()).decode(),"Content-Type":"application/json"}
 h.update(headers or {})
 req=urllib.request.Request(BASE+path,headers=h,data=None if body is None else json.dumps(body,ensure_ascii=False).encode(),method=method)
 try:
  with urllib.request.urlopen(req,timeout=40)as r:
   data=r.read();return json.loads(data)if data else {}
 except urllib.error.HTTPError as err:raise RuntimeError(f"{method} {path}: {err.code} {err.read().decode()[:1000]}")
def save(name,obj,folder=E):(folder/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")
def folder(uid,title):
 try:return api("/api/folders/"+uid)
 except RuntimeError:return api("/api/folders","POST",{"uid":uid,"title":title})
def prom(expr,instant=False):
 return {"refId":"A","datasource":{"type":"prometheus","uid":"prometheus"},"expr":expr,"editorMode":"code","legendFormat":"{{instance}}","instant":instant,"range":not instant,"format":"time_series","intervalMs":5000,"maxDataPoints":500}
def sql(text,kind="pg",format="table"):
 return {"refId":"A","datasource":{"type":"grafana-postgresql-datasource"if kind=="pg"else"mysql","uid":"shop-pg"if kind=="pg"else"delivery-mysql"},"rawSql":text,"format":format,"rawQuery":True,"editorMode":"code","intervalMs":1000,"maxDataPoints":1000}
def upload(d,folderuid="lab2-manual"):
 d["id"]=None
 return api("/api/dashboards/db","POST",{"dashboard":d,"folderUid":folderuid,"overwrite":True,"message":"HSE lab2"})
def frames(query,start=None,end=None):
 now=int(time.time()*1000)
 return api("/api/ds/query","POST",{"queries":[query],"from":str(start or now-900000),"to":str(end or now)})
def export(uid,name):
 d=api("/api/dashboards/uid/"+uid);save(name,d["dashboard"],X);return d

