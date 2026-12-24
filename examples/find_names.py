"""Find domain names for a description: python3 find_names.py "A booking app for dog walkers" """
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "https://api.namingfox.com/v1"
HEADERS = {
    "Authorization": f"Bearer {os.environ['NAMINGFOX_KEY']}",
    "Content-Type": "application/json",
    "User-Agent": "namingfox-example/1.0",  # Python's default name is refused
}


def call(method, path, body=None, headers=None):
    request = urllib.request.Request(API + path, method=method, headers={**HEADERS, **(headers or {})},
                                     data=json.dumps(body).encode() if body else None)
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as error:
        sys.exit(f"{error.code}: {error.read().decode()}")


description = sys.argv[1] if len(sys.argv) > 1 else "A booking app for dog walkers in small towns."
search = call("POST", "/searches", {"description": description, "rules": {"target": 3}},
              {"Idempotency-Key": str(uuid.uuid4())})
while search["status"] == "running":
    time.sleep(10)
    search = call("GET", f"/searches/{search['id']}")

if search["status"] == "failed":
    sys.exit(search["error"])
for name in search["names"]:
    print(f"{name['score']:.1f}  {name['domain']}\n     {name['reasoning']}\n")
