import urllib.request,time
for _ in range(100):
    urllib.request.urlopen("http://127.0.0.1:5001/",timeout=5).read()
    time.sleep(0.05)
print("Отправлено 100 запросов")

