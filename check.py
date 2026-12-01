import json, re, urllib.request, os, difflib

URLS = [
    "https://nust.edu.pk/admissions/scholarships",
    "https://www.ilmkidunya.com/nust-net-entry-test/test-dates",
    "https://www.pakadmissions.com/national-university-of-sciences-technology-islamabad-nust-nust-net-schedule-2027",
    "https://admissions.nu.edu.pk",
]

def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    h = urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "ignore")
    h = re.sub(r"(?is)<(script|style).*?</\1>", "", h)
    t = re.sub(r"(?s)<[^>]+>", "\n", h)
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
    return [x for x in lines if len(x) > 3][:400]

old = json.load(open("state.json")) if os.path.exists("state.json") else {}
new, msgs = {}, []
for u in URLS:
    try:
        new[u] = get(u)
    except Exception as e:
        print("fail", u, e)
        new[u] = old.get(u, [])
        continue
    if u in old:
        add = [l for l in difflib.unified_diff(old[u], new[u], lineterm="", n=0)
               if l.startswith("+") and not l.startswith("+++")]
        if add:
            msgs.append("**" + u + "**\n" + "\n".join(add[:30]))
json.dump(new, open("state.json", "w"))
if msgs:
    body = "\n\n".join(msgs)[:60000]
    api = "https://api.github.com/repos/" + os.environ["GITHUB_REPOSITORY"] + "/issues"
    req = urllib.request.Request(
        api,
        data=json.dumps({"title": "Test pages changed", "body": body}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "Accept": "application/vnd.github+json"},
    )
    urllib.request.urlopen(req)
