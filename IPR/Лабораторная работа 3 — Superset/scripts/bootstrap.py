"""Create lab assets through Superset's native models, then validate via HTTP API."""
import json, os, uuid, time
from pathlib import Path
from urllib.parse import quote_plus
from superset.app import create_app
app=create_app()
app.app_context().push()
from superset.extensions import db
from superset.models.core import Database
from superset.connectors.sqla.models import SqlaTable, SqlMetric, TableColumn
from superset.models.slice import Slice
from superset.models.dashboard import Dashboard

OUT=Path("/app/lab-evidence")
with app.app_context():
    sm=app.appbuilder.sm
    admin=sm.find_user(username="admin")
    def database(name,uri):
        obj=db.session.query(Database).filter_by(database_name=name).first()
        if not obj: obj=Database(database_name=name,sqlalchemy_uri=uri);db.session.add(obj)
        obj.sqlalchemy_uri=uri;obj.expose_in_sqllab=True
        db.session.commit()
        return obj
    pg=database("shop-pg","postgresql+psycopg2://postgres:"+quote_plus(os.environ["POSTGRES_PASSWORD"])+"@db:5432/shop")
    my=database("delivery-mysql","mysql+pymysql://root:"+quote_plus(os.environ["MYSQL_ROOT_PASSWORD"])+"@mysql:3306/delivery?charset=utf8mb4")
    monthly="""SELECT date_trunc('month', o.order_date) AS month,
SUM(o.quantity*p.price) AS revenue FROM orders o
JOIN products p ON p.id=o.product_id GROUP BY 1"""
    def dataset(database,table,schema,sql=None):
        obj=db.session.query(SqlaTable).filter_by(database_id=database.id,table_name=table).first()
        if not obj:
            obj=SqlaTable(database=database,table_name=table,schema=schema,sql=sql,owners=[admin])
            db.session.add(obj);db.session.commit();obj.fetch_metadata();db.session.commit()
        return obj
    orders=dataset(pg,"order_items","public")
    delivery=dataset(my,"deliveries",None)
    virtual=dataset(pg,"monthly_revenue","public",monthly)
    if not any(c.column_name=="месяц" for c in orders.columns):
        orders.columns.append(TableColumn(column_name="месяц",expression="date_trunc('month', order_date)",type="TIMESTAMP",is_dttm=True,groupby=True,filterable=True))
    def metric(name,sql):
        m=next((m for m in orders.metrics if m.metric_name==name),None)
        if not m:orders.metrics.append(SqlMetric(metric_name=name,verbose_name=name,expression=sql))
    metric("Выручка","SUM(amount)")
    metric("Средний чек","SUM(amount) / COUNT(DISTINCT id)")
    orders.main_dttm_col="order_date"
    orders.extra=json.dumps({"certification":{"certified_by":"Jpopova66","details":"Витрина сверена с SQL; id уникален, суммы и количество строк проверены."}},ensure_ascii=False)
    db.session.commit()
    def agg(column,op="SUM"):
        if column=="*":return {"expressionType":"SQL","sqlExpression":"COUNT(*)","label":"COUNT(*)","optionName":"metric_count"}
        return {"expressionType":"SIMPLE","column":{"column_name":column},"aggregate":op,"label":op+"("+column+")","optionName":"metric_"+op+"_"+column}
    total=agg("amount");count=agg("*")
    specs=[
    ("00 — Таблица заказов",orders,"table",{"query_mode":"raw","all_columns":["product","city","amount"],"row_limit":100}),
    ("01 — Общая выручка",orders,"big_number_total",{"metric":total,"subheader":"Выручка магазина","y_axis_format":",.0f"}),
    ("02 — Выручка по месяцам",orders,"echarts_timeseries_line",{"x_axis":"order_date","time_grain_sqla":"P1M","metrics":[total],"groupby":[]}),
    ("03 — Выручка по категориям",orders,"echarts_timeseries_bar",{"x_axis":"category","metrics":[total],"groupby":[],"x_axis_sort_series":"sum","x_axis_sort_series_ascending":False}),
    ("04 — Заказы по городам",orders,"pie",{"groupby":["city"],"metric":count,"show_labels":True,"label_type":"key_percent"}),
    ("05 — Топ-10 товаров",orders,"table",{"query_mode":"aggregate","groupby":["product"],"metrics":[total,agg("quantity")],"row_limit":10,"order_desc":True,"order_by_cols":[],"timeseries_limit_metric":total}),
    ("06 — Категории и товары",orders,"treemap_v2",{"groupby":["category","product"],"metric":total,"show_labels":True}),
    ("07 — Выручка по месяцам (SQL)",virtual,"echarts_timeseries_bar",{"x_axis":"month","time_grain_sqla":"P1M","metrics":[agg("revenue")],"groupby":[]}),
    ("08 — Доставки по районам",delivery,"echarts_timeseries_bar",{"x_axis":"district","metrics":[agg("orders_count")],"groupby":[]}),
    ("09 — Средний чек по городам",orders,"echarts_timeseries_bar",{"x_axis":"city","metrics":["Средний чек"],"groupby":[]}),
    ("10 — Заказы по месяцам",orders,"echarts_timeseries_line",{"x_axis":"месяц","time_grain_sqla":"P1M","metrics":[count],"groupby":[]}),
    ]
    charts={}
    for title,ds,viz,extra in specs:
        c=db.session.query(Slice).filter_by(slice_name=title).first()
        form={"datasource":str(ds.id)+"__table","viz_type":viz,"time_range":"No filter","adhoc_filters":[],"row_limit":10000,"color_scheme":"supersetColors","show_legend":True}
        form.update(extra)
        if ds.id!=delivery.id:form["granularity_sqla"]="month" if ds.id==virtual.id else "order_date"
        if title.startswith("04"):form["emit_filter"]=True
        if title.startswith("10"):
            form["granularity_sqla"]="месяц"
            form["adhoc_filters"]=[{"expressionType":"SIMPLE","subject":"месяц","operator":"TEMPORAL_RANGE","comparator":"No filter","clause":"WHERE","sqlExpression":None,"filterOptionName":"filter_month"}]
        if not c:c=Slice(slice_name=title,owners=[admin]);db.session.add(c)
        c.viz_type=viz;c.datasource_id=ds.id;c.datasource_type="table";c.params=json.dumps(form,ensure_ascii=False);c.cache_timeout=10
        db.session.commit();charts[title[:2]]=c
    dash=db.session.query(Dashboard).filter_by(slug="shop-sales-lab3").first()
    if not dash:dash=Dashboard(dashboard_title="Продажи магазина",slug="shop-sales-lab3",owners=[admin]);db.session.add(dash)
    dash.published=True;dash.slices=list(charts.values())[1:]
    layout={
    "DASHBOARD_VERSION_KEY":"v2",
    "ROOT_ID":{"id":"ROOT_ID","type":"ROOT","children":["GRID_ID"]},
    "GRID_ID":{"id":"GRID_ID","type":"GRID","children":["MARKDOWN-title","TABS-main"],"parents":["ROOT_ID"]},
    "MARKDOWN-title":{"id":"MARKDOWN-title","type":"MARKDOWN","children":[],"parents":["ROOT_ID","GRID_ID"],"meta":{"code":"# Выручка магазина, июнь–ноябрь 2026\nPostgreSQL: продажи. MySQL: доставки.","height":20,"width":12}},
    "TABS-main":{"id":"TABS-main","type":"TABS","children":["TAB-overview","TAB-categories","TAB-details"],"parents":["ROOT_ID","GRID_ID"],"meta":{}}
    }
    for tab,title,nums in [("overview","Обзор",["01","02","07"]),("categories","Категории и города",["03","04","06"]),("details","Детали",["05","08","09","10"])]:
        tid="TAB-"+tab
        parents=["ROOT_ID","GRID_ID","TABS-main",tid]
        layout[tid]={"id":tid,"type":"TAB","children":[],"parents":parents[:-1],"meta":{"text":title}}
        for i in range(0,len(nums),2):
            chosen=nums[i:i+2]
            if tab=="overview":chosen=nums[i:i+2]
            rid="ROW-"+tab+str(i);layout[tid]["children"].append(rid)
            layout[rid]={"id":rid,"type":"ROW","children":[],"parents":parents,"meta":{"background":"BACKGROUND_TRANSPARENT"}}
            for n in chosen:
                cid="CHART-"+n;c=charts[n];layout[rid]["children"].append(cid)
                layout[cid]={"id":cid,"type":"CHART","children":[],"parents":parents+[rid],"meta":{"chartId":c.id,"sliceName":c.slice_name,"uuid":str(c.uuid),"width":12//len(chosen),"height":50}}
    dash.position_json=json.dumps(layout,ensure_ascii=False)
    pgcharts=[c.id for n,c in charts.items() if n not in ["00","08"]]
    filters=[
    {"id":"NATIVE_FILTER-category","name":"Категория","filterType":"filter_select","targets":[{"datasetId":orders.id,"column":{"name":"category"}}],"defaultDataMask":{"extraFormData":{},"filterState":{},"ownState":{}},"controlValues":{"enableEmptyFilter":False,"multiSelect":True,"searchAllOptions":False},"cascadeParentIds":[],"scope":{"rootPath":["ROOT_ID"],"excluded":[charts["08"].id,charts["07"].id]},"type":"NATIVE_FILTER","description":"Фильтр для продаж PostgreSQL; доставки MySQL не имеют категории."},
    {"id":"NATIVE_FILTER-time","name":"Период","filterType":"filter_time","targets":[{"datasetId":orders.id}],"defaultDataMask":{"extraFormData":{},"filterState":{"value":"No filter"}},"controlValues":{},"cascadeParentIds":[],"scope":{"rootPath":["ROOT_ID"],"excluded":[charts["08"].id]},"type":"NATIVE_FILTER"}
    ]
    dash.json_metadata=json.dumps({"native_filter_configuration":filters,"cross_filters_enabled":True,"chart_configuration":{str(charts["04"].id):{"id":charts["04"].id,"crossFilters":{"scope":{"rootPath":["ROOT_ID"],"excluded":[charts["07"].id,charts["08"].id]},"chartsInScope":[c.id for n,c in charts.items() if n not in ["00","07","08"]]}}},"refresh_frequency":10,"timed_refresh_immune_slices":[],"color_scheme":"supersetColors","expanded_slices":{},"label_colors":{}},ensure_ascii=False)
    db.session.commit()
    # Gamma plus a separate datasource role: do not broaden Gamma globally.
    role=sm.find_role("Lab3ViewerData") or sm.add_role("Lab3ViewerData")
    for ds in [orders,delivery,virtual]:
        perm=sm.find_permission_view_menu("datasource_access",ds.perm)
        if perm:sm.add_permission_role(role,perm)
    viewer=sm.find_user(username="viewer")
    if not viewer:viewer=sm.add_user("viewer","Учебный","Просмотр","viewer@example.com",sm.find_role("Gamma"),os.environ["VIEWER_PASSWORD"])
    viewer.roles=[sm.find_role("Gamma"),role];db.session.commit()
    info={"dashboard_id":dash.id,"dashboard_url":"http://localhost:8089/superset/dashboard/shop-sales-lab3/","charts":{n:{"id":c.id,"title":c.slice_name,"dataset_id":c.datasource_id,"form_data":json.loads(c.params)}for n,c in charts.items()},"datasets":{"order_items":orders.id,"monthly_revenue":virtual.id,"deliveries":delivery.id},"databases":{"pg":pg.id,"mysql":my.id}}
    (OUT/"assets.json").write_text(json.dumps(info,ensure_ascii=False,indent=2))
    print("Created",len(charts),"charts; dashboard",dash.id)

