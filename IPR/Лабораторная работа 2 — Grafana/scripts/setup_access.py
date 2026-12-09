"""Create the read-only lab account after first startup; passwords come from .env."""
from client import *
import time
for _ in range(60):
 try:api("/api/health");break
 except:time.sleep(2)
folder("production","Production")
api("/api/folders/production/permissions","POST",{"items":[{"role":"Viewer","permission":1},{"role":"Editor","permission":2}]})
ivan=next((u for u in api("/api/users")if u["login"]=="ivan"),None)
if not ivan:ivan=api("/api/admin/users","POST",{"name":"Ivan Viewer","email":"ivan@example.com","login":"ivan","password":ENV["VIEWER_PASSWORD"]})
api("/api/org/users/"+str(ivan["id"]),"PATCH",{"role":"Viewer"})
print("Ivan Viewer and folder permissions configured.")

