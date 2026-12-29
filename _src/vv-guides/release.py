"""Publishes the next guides from held.txt: python3 release.py [count] [--dry]
held.txt is in release order. A line starting with "#" is held back and never released by this script.
Commits only guide files, pushes to master, then checks each new page on azai.ca. Any failure stops before the push."""
import datetime, glob, json, os, re, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
dry = "--dry" in sys.argv; n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 13)
def git(*a, ok=False):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    if r.returncode and not ok: sys.exit(f"STOPPED: git {' '.join(a)}\n{r.stderr or r.stdout}")
    return r.stdout.strip()
if git("status", "--porcelain"): sys.exit("STOPPED: the folder has uncommitted changes")
git("fetch", "origin", "master"); git("rebase", "origin/master")
today = datetime.date.today().isoformat()
if not dry and "--again" not in sys.argv and f"Guides: {today}" in git("log", "--format=%s", "-20"): sys.exit("Already released today; nothing done")
hp = os.path.join(HERE, "held.txt"); lines = open(hp).read().splitlines()
batch = [l.strip() for l in lines if l.strip() and not l.startswith("#")][:n]
if not batch: sys.exit("ALL RELEASED: nothing left in the queue")
def undo(msg): git("checkout", "--", "."); git("clean", "-fdq", "voicevault/guides"); sys.exit("STOPPED, nothing published: " + msg)
for s in batch:
    p = os.path.join(HERE, s + ".html"); t = open(p).read(); m = re.match(r"<!--(.*?)-->", t, re.S)
    j = json.loads(m.group(1)); j["published"] = today
    open(p, "w").write("<!--" + json.dumps(j, ensure_ascii=False, indent=1) + "-->" + t[m.end():])
open(hp, "w").write("\n".join(l for l in lines if l.strip() not in batch) + "\n")
b = subprocess.run([sys.executable, os.path.join(HERE, "build.py")], capture_output=True, text=True)
if b.returncode or "too long" in b.stdout: undo(b.stdout + b.stderr)
out = os.path.join(ROOT, "voicevault", "guides"); bad = []
for f in glob.glob(out + "/*.html"):
    t = open(f).read()
    for h in re.findall(r'href="([a-z0-9-]+\.html)', t):
        if not os.path.exists(os.path.join(out, h)): bad.append(f"{os.path.basename(f)} links to missing {h}")
    for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S): json.loads(x)
sm = open(os.path.join(ROOT, "sitemap.xml")).read()
bad += [f"{s} missing" for s in batch if not os.path.exists(f"{out}/{s}.html") or f"/{s}.html<" not in sm]
if bad: undo("; ".join(bad[:10]))
if dry: print("DRY RUN OK:", *batch); git("checkout", "--", "."); git("clean", "-fdq", "voicevault/guides"); sys.exit()
git("add", "_src/vv-guides", "voicevault/guides", "sitemap.xml")
git("commit", "-m", f"Guides: {today}, {len(batch)} new articles\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>")
git("push", "origin", "HEAD:master")
urls = [f"https://azai.ca/voicevault/guides/{s}.html" for s in batch]; left = list(urls)
for _ in range(24):
    time.sleep(15); still = []
    for u in left:
        try: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15)
        except Exception: still.append(u)
    left = still
    if not left: break
rest = sum(1 for l in open(hp) if l.strip() and not l.startswith("#"))
print(f"RELEASED {len(batch) - len(left)} of {len(batch)}, {rest} still queued"); print("\n".join(urls))
if left: print("NOT LIVE YET:", *left)
