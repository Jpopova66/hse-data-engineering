import sys, time
if sys.argv[1] == "cpu":
    end = time.monotonic() + 180
    while time.monotonic() < end:
        sum(i*i for i in range(10000))
else:
    chunks = []
    while True:
        chunks.append(bytearray(8 * 1024 * 1024))
        time.sleep(0.1)
