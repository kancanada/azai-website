"""Makes a 1200x630 share image for each guide that lacks one (macOS, needs Chrome and ffmpeg): python3 images.py [--all]"""
import glob, html, json, os, re, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(os.path.join(HERE, "..", "..", "voicevault")); OUT = V + "/guides/img"
os.makedirs(OUT, exist_ok=True); L = []
for f in sorted(glob.glob(HERE + "/*.html")):
    s = os.path.basename(f)[:-5]; j = json.loads(re.match(r"<!--(.*?)-->", open(f).read(), re.S)[1])
    if "--all" in sys.argv or not os.path.exists(f"{OUT}/{s}.jpg"): L.append((s, j["h1"], j.get("topic", "")))
T = tempfile.mkdtemp(); shutil.copy(V + '/geist.ttf', T); N = 16; P = []
for b in range(0, len(L), N):
    c = "".join(f'<div class=c><div class=t><img src="file://{V}/icon.png">VoiceVault guides</div><h1 style="font-size:{84 if len(h) < 45 else 72 if len(h) < 70 else 60}px">{html.escape(h)}</h1><p>azai.ca</p></div>' for _, h, _ in L[b:b+N])
    open(f"{T}/{b}.html", "w").write(f'<meta charset=utf-8><style>@font-face{{font-family:G;src:url(geist.ttf);font-weight:100 900}}*{{margin:0;box-sizing:border-box}}body{{font-family:G;width:1200px}}.c{{width:1200px;height:630px;padding:64px 72px;display:flex;flex-direction:column;justify-content:space-between;background:radial-gradient(900px 600px at 0 0,#DCD2FF,transparent 70%),#F4F2FA;color:#121214;border-bottom:14px solid #6D4AFF}}.t{{display:flex;align-items:center;gap:18px;font-size:30px;font-weight:600}}.t img{{width:56px;border-radius:14px}}h1{{letter-spacing:-.035em;line-height:1.05;text-wrap:balance}}p{{font-size:28px;color:#4A4A57}}</style>{c}')
    P.append(subprocess.Popen(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={T}/u{b}", "--allow-file-access-from-files", "--timeout=8000", "--hide-scrollbars", f"--window-size=1200,{630*N}", f"--screenshot={T}/{b}.png", f"file://{T}/{b}.html"], stdout=-3, stderr=-3))
for _ in range(80):
    if all(os.path.exists(f"{T}/{b}.png") for b in range(0, len(L), N)): break
    time.sleep(1)
time.sleep(2)
for p in P: p.terminate()
for i, (s, _, _) in enumerate(L):
    b = i // N * N
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{T}/{b}.png", "-vf", f"crop=1200:630:0:{(i - b) * 630}", "-frames:v", "1", "-update", "1", "-q:v", "4", f"{OUT}/{s}.jpg"], check=True)
print("made", len(L))
