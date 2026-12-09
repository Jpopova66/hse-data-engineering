from flask import Flask
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

requests_total = Counter(
    "app_requests_total",
    "Всего запросов к приложению",
    ["endpoint"],
)


@app.route("/")
def hello():
    requests_total.labels(endpoint="/").inc()
    return "Hello from monitored app!"


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)

