from client import *
import copy,datetime
source=api("/api/dashboards/uid/lab2-server")["dashboard"]
snap=copy.deepcopy(source);start=int((time.time()-1800)*1000);end=int(time.time()*1000)
info=[]
for panel in snap["panels"]:
 dataframes=[]
 for target in panel.get("targets",[]):
  target=copy.deepcopy(target)
  target["expr"]=target.get("expr","").replace("$instance",".*").replace("$job",".*")
  result=frames(target,start,end)
  for value in result.get("results",{}).values():
   if value.get("error"):raise RuntimeError(value["error"])
   for frame in value.get("frames",[]):
    schema=frame["schema"];values=frame.get("data",{}).get("values",[])
    fields=[]
    for i,field in enumerate(schema.get("fields",[])):
     out=copy.deepcopy(field);out["values"]=values[i]if i<len(values)else[];fields.append(out)
    dataframes.append({**{k:v for k,v in schema.items()if k!="fields"},"fields":fields})
 if panel["type"]=="table":
  rows=[]
  for frame in dataframes:
   number=next((f for f in frame["fields"]if f["type"]=="number"),None)
   clock=next((f for f in frame["fields"]if f["type"]=="time"),None)
   if number and clock and number["values"]:
    rows.append({"Time":clock["values"][-1],**number.get("labels",{}),"Value":number["values"][-1]})
  if rows:
   columns=["Time"]+sorted({k for r in rows for k in r if k not in ["Time","Value"]})+["Value"]
   fields=[{"name":k,"type":"time"if k=="Time"else"number"if k=="Value"else"string","config":{},"values":[r.get(k)for r in rows]}for k in columns]
   dataframes=[{"name":"Targets","refId":"A","fields":fields}]
 panel["snapshotData"]=dataframes;panel["targets"]=[]
 info.append({"panel_id":panel["id"],"title":panel["title"],"frames":len(dataframes),"rows":[len(f["fields"][0]["values"])if f["fields"]else 0 for f in dataframes]})
snap["id"]=source["id"];snap["uid"]=source["uid"];snap["title"]="Сервер — учебный снапшот";snap["editable"]=False;snap["refresh"]=""
snap["templating"]={"list":[]};snap["annotations"]={"list":[]}
def iso(ms):return datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).isoformat().replace("+00:00","Z")
snap["time"]={"from":iso(start),"to":iso(end)};snap["timepicker"]={"hidden":True}
save("server-snapshot.json",snap,X)
response=api("/api/snapshots","POST",{"dashboard":snap,"name":"Сервер — учебный снапшот","external":False,"expires":0})
# Deletion token stays only in the local private file.
(ROOT/".snapshot-private.json").write_text(json.dumps(response),encoding="utf8")
public={k:v for k,v in response.items()if k not in ["deleteKey","deleteUrl"]};public["panels"]=info;public["from"]=iso(start);public["to"]=iso(end);save("snapshot-check.json",public)
print("Local snapshot created:",public["url"],"panels:",len(info),flush=True)

