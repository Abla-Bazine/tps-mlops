"""Exercise le Service Kubernetes et compte les réponses par pod."""
import collections, json, sys, time, urllib.request

URL = "http://fraude-api/predict"
DURATION = int(sys.argv[1]) if len(sys.argv) > 1 else 10
body = json.dumps({"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}).encode()
per_pod, end = collections.Counter(), time.time() + DURATION
while time.time() < end:
    versions, pods, errors, start = collections.Counter(), set(), 0, time.time()
    while time.time() - start < 2:
        try:
            request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
            response = json.load(urllib.request.urlopen(request, timeout=2))
            versions["v" + response["version"]] += 1
            pods.add(response["hote"])
            per_pod[response["hote"]] += 1
        except Exception:
            errors += 1
        time.sleep(0.05)
    print(time.strftime("%H:%M:%S"), dict(versions), "pods:", len(pods), "erreurs:", errors, flush=True)
print("reponses par pod :", dict(per_pod))
