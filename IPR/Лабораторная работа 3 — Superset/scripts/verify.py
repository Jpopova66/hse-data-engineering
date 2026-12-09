import json, os
from pathlib import Path
from superset.app import create_app
app=create_app()
app.app_context().push()
from superset.extensions import db
from superset.models.dashboard import Dashboard
from superset.models.slice import Slice
from sqlalchemy import text
OUT=Path("/app/lab-evidence")
with app.app_context():
    from superset.models.core import Database
    pg=db.session.query(Database).filter_by(database_name="shop-pg").one()
    my=db.session.query(Database).filter_by(database_name="delivery-mysql").one()
    checks={
      "totals":"SELECT count(*) AS rows,count(DISTINCT id) AS orders,sum(amount) AS revenue FROM order_items",
      "categories":"SELECT category,sum(amount) AS revenue FROM order_items GROUP BY category ORDER BY revenue DESC",
      "cities":"SELECT city,count(*) AS orders,sum(amount) AS revenue FROM order_items GROUP BY city ORDER BY orders DESC",
      "monthly":"SELECT date_trunc('month',order_date) AS month,sum(amount) AS revenue FROM order_items GROUP BY 1 ORDER BY 1",
      "top5":"SELECT product,sum(amount) AS revenue FROM order_items GROUP BY product ORDER BY revenue DESC LIMIT 5",
      "avg_check":"SELECT city,round(avg(amount),2) AS avg_check FROM order_items GROUP BY city ORDER BY avg_check DESC",
      "electronics":"SELECT count(*) AS orders,sum(amount) AS revenue FROM order_items WHERE category='Электроника'",
      "quarter":"SELECT count(*) AS orders,sum(amount) AS revenue FROM order_items WHERE order_date>='2026-09-01' AND order_date<'2026-12-01'",
    }
    results={}
    with pg.get_sqla_engine() as engine:
      with engine.connect() as conn:
        for name,sql in checks.items():results[name]=[dict(r._mapping)for r in conn.execute(text(sql))]
    with my.get_sqla_engine() as engine:
      with engine.connect() as conn:results["deliveries"]=[dict(r._mapping)for r in conn.execute(text("SELECT district,sum(orders_count) AS orders_count FROM deliveries GROUP BY district ORDER BY orders_count DESC"))]
    # Flask test client exercises authentication and actual Superset endpoints.
    client=app.test_client()
    # Obtain CSRF using JWT authentication.
    token=client.post("/api/v1/security/login",json={"username":"admin","password":os.environ["ADMIN_PASSWORD"],"provider":"db","refresh":True}).json["access_token"]
    auth={"Authorization":"Bearer "+token}
    csrf=client.get("/api/v1/security/csrf_token/",headers=auth).json["result"]
    auth["X-CSRFToken"]=csrf
    results["connections"]={}
    for database in [pg,my]:
      response=client.post("/api/v1/database/test_connection/",json={"database_name":database.database_name,"sqlalchemy_uri":database.sqlalchemy_uri,"extra":"{}"},headers=auth)
      results["connections"][database.database_name]={"status":response.status_code,"response":response.json}
    (OUT/"checks-final.json").write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str))
    print(json.dumps(results,ensure_ascii=False,indent=2,default=str))

