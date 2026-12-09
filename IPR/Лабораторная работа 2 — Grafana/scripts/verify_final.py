from client import *
import copy,urllib.request
checks={}
checks['datasources']={d['uid']:api('/api/datasources/uid/'+d['uid']+'/health')['status'] for d in api('/api/datasources')}
assert len(checks['datasources'])==3 and all(v=='OK' for v in checks['datasources'].values())
names={'lab2-server':'server-dashboard.json','lab2-sales':'sales-dashboard.json','lab2-summary':'summary-dashboard.json','lab2-node-full':'node-exporter-full.json','lab2-postgres-exporter':'postgres-exporter-dashboard.json'}
checks['dashboards']={}
for uid,name in names.items():
 d=export(uid,name);checks['dashboards'][uid]={'title':d['dashboard']['title'],'provisioned':d['meta']['provisioned'],'folder':d['meta'].get('folderTitle')}
 assert d['meta']['provisioned']
d=api('/api/dashboards/uid/lab2-server');panels=d['dashboard']['panels']
assert d['meta']['folderUid']=='production'
assert [p['type'] for p in panels]==['timeseries','stat','gauge','bargauge','table']
assert panels[3]['fieldConfig']['defaults']['unit']=='decbytes'
checks['server_panels']=[]
for p in panels:
 q=copy.deepcopy(p['targets'][0]);q['expr']=q['expr'].replace('$instance','.*').replace('$job','.*')
 r=frames(q)['results']['A'];assert not r.get('error') and r.get('frames')
 checks['server_panels'].append({'title':p['title'],'type':p['type'],'frames':len(r['frames'])})
with urllib.request.urlopen('http://127.0.0.1:9091/api/v1/targets')as r:targets=json.load(r)['data']['activeTargets']
checks['targets']=[{'instance':t['labels']['instance'],'health':t['health']}for t in targets]
assert len(targets)==4 and all(t['health']=='up'for t in targets)
rules=api('/api/prometheus/grafana/api/v1/rules')
save('alert-final-state.json',rules)
checks['alert_rules']=rules
checks['viewer']=json.loads((E/'viewer-rights-check.json').read_text('utf8'))
assert not checks['viewer']['viewer_can_edit'] and checks['viewer']['admin_endpoint_status']==403
checks['snapshot']=json.loads((E/'snapshot-anonymous-check.json').read_text('utf8'))
assert checks['snapshot']['snapshot_data_unchanged'] and checks['snapshot']['live_query_requests']==0
assert checks['snapshot']['unauthenticated_live_dashboard_status']==401
checks['annotations']=api('/api/annotations?dashboardUID=lab2-server')
assert len(checks['annotations'])>=2
checks['result']='PASS'
save('verification-summary.json',checks)
print('PASS: 3 healthy data sources, 5 provisioned dashboards, 5 panel types, 4 UP targets, Viewer and public static snapshot.')
