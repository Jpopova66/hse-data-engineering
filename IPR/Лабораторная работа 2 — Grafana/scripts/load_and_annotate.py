from client import *
import subprocess,time
start=int(time.time()*1000)
api("/api/annotations","POST",{"dashboardUID":"lab2-server","panelId":1,"time":start,"tags":["lab2","load"],"text":"Проверка нагрузки"})
subprocess.run(["docker","run","--rm","--cpus","2","alpine:latest","sh","-c","yes >/dev/null & yes >/dev/null & sleep 25; kill $(jobs -p) 2>/dev/null; exit 0"],check=True)
api("/api/annotations","POST",{"dashboardUID":"lab2-server","panelId":1,"time":int(time.time()*1000),"tags":["lab2","load"],"text":"Нагрузочный тест"})
print("Load finished; two annotations saved.")

