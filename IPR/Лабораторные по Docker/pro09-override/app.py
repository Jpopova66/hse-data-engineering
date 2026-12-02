from flask import Flask, render_template_string
import os
import psycopg2
import redis

app = Flask(__name__)
PAGE_TITLE = "Dev live edit — Yulia"

@app.get("/")
def index():
    with psycopg2.connect(host=os.getenv("DB_HOST", "db"), dbname="mydb",
                          user="postgres", password=os.environ["DB_PASSWORD"]) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT name FROM users ORDER BY id")
            users = [row[0] for row in cur.fetchall()]
    visits = redis.Redis(host=os.getenv("CACHE_HOST", "cache")).incr("visits") if os.getenv("CACHE_HOST") else None
    return render_template_string("<h1>{{title}}</h1><ul>{% for u in users %}<li>{{u}}</li>{% endfor %}</ul>{% if visits is not none %}<p>Visits: {{visits}}</p>{% endif %}", title=PAGE_TITLE, users=users, visits=visits)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
