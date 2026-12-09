import os
import pymysql
pymysql.install_as_MySQLdb()
SECRET_KEY = os.environ["SUPERSET_SECRET_KEY"]
FEATURE_FLAGS = {"DASHBOARD_CROSS_FILTERS": True}
WTF_CSRF_ENABLED = True
DATA_CACHE_CONFIG = {"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 10}

