"""Builds azai.ca/voicevault/guides/ from the fragments here: python3 build.py
Folders starting with "_" aren't published by GitHub Pages, so this source stays private to the repo."""
import json, os, re, html
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "voicevault", "guides")
SITE = "https://azai.ca/voicevault/guides/"
PLAY = "https://play.google.com/store/apps/details?id=com.azai.voicevault&amp;referrer=utm_source%3Dazai.ca%26utm_medium%3Dguide%26utm_campaign%3D{slug}"
UPDATED = "2026-10-31"
import datetime
def nice(d): return datetime.date.fromisoformat(d).strftime("%-d %B %Y")

ORG = {"@type": "Organization", "name": "Kan Canada Trading Corp.", "url": "https://azai.ca/", "logo": {"@type": "ImageObject", "url": "https://azai.ca/logo.png"}}

CSS = """
@font-face{font-family:Geist;src:url(../geist.ttf);font-weight:100 900;font-display:swap}
:root{--bg:#F4F2FA;--ink:#121214;--ink2:#4A4A57;--ink3:#8A8A98;--violet:#6D4AFF;--line:rgba(18,18,20,.1)}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Geist,-apple-system,BlinkMacSystemFont,sans-serif;color:var(--ink);line-height:1.65;-webkit-font-smoothing:antialiased;
 background:radial-gradient(1000px 700px at 0% 0%,#E4DCFF 0%,transparent 65%),var(--bg) no-repeat}
a{color:var(--violet)}
.wrap{max-width:760px;margin:0 auto;padding:0 22px}
nav[aria-label=Main]{display:flex;justify-content:space-between;align-items:center;padding:22px 0}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:17px;text-decoration:none;color:var(--ink)}
.brand img{width:30px;height:30px;border-radius:8px}
nav .links a{color:var(--ink2);text-decoration:none;font-size:14px;margin-left:18px}
.crumbs{font-size:14px;color:var(--ink3);margin:18px 0 10px}.crumbs a{color:var(--ink3)}
h1{font-size:clamp(34px,5vw,48px);line-height:1.08;letter-spacing:-.03em;font-weight:700;margin-bottom:14px}
.meta{font-size:14px;color:var(--ink3);margin-bottom:28px}
.answer{background:#fff;border-radius:20px;padding:22px 24px;margin:0 0 30px;border-left:4px solid var(--violet)}
.answer b{display:block;font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--violet);margin-bottom:6px}
article h2{font-size:28px;line-height:1.2;letter-spacing:-.02em;margin:42px 0 12px}
article h3{font-size:20px;margin:28px 0 8px}
article p,article li{font-size:18px;color:#26262e}
article p{margin:0 0 16px}
article ul,article ol{margin:0 0 18px 22px}article li{margin-bottom:8px}
.table{overflow-x:auto;margin:10px 0 24px;background:#fff;border-radius:16px}
table{border-collapse:collapse;width:100%;font-size:15px;min-width:560px}
th,td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:13px;letter-spacing:.04em;text-transform:uppercase;color:var(--ink2)}
blockquote.copy{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px 22px;margin:10px 0 24px;font-size:17px}
.topics{margin:18px 0 6px}.topics a{display:inline-block;margin:0 14px 8px 0}
article input[type=number]{font:inherit;color:inherit;width:100%;max-width:260px;padding:10px 14px;margin-top:4px;border:1px solid var(--line);border-radius:12px;background:#fff}
article button{font:inherit;font-size:16px;font-weight:600;color:#fff;background:var(--violet);border:0;border-radius:999px;padding:12px 24px;margin:0 8px 8px 0;cursor:pointer}article button+button{background:#fff;color:var(--ink);border:1px solid var(--line)}
.note{font-size:15px;color:var(--ink2)}
.disclose{font-size:15px;color:var(--ink2);background:rgba(109,74,255,.07);border-radius:14px;padding:14px 18px;margin:0 0 26px}
.cta{background:#121214;color:#fff;border-radius:26px;padding:30px;margin:44px 0;display:flex;gap:22px;align-items:center;flex-wrap:wrap}
.cta div{flex:1 1 300px}.cta h3{font-size:22px;margin-bottom:6px;color:#fff}.cta p{color:#C9C9D6;font-size:16px;margin:0}
.cta img{border-radius:16px;height:auto;flex:0 0 auto}.cta p{margin-bottom:18px!important}.cta a{display:inline-block;background:#E5392F;color:#fff;text-decoration:none;font-weight:700;border-radius:999px;padding:14px 26px;white-space:nowrap}
details{border-top:1px solid var(--line);padding:16px 0}details:last-of-type{border-bottom:1px solid var(--line)}
summary{cursor:pointer;font-weight:600;font-size:18px}
details p{margin-top:8px}
.sources li{font-size:15px}
.more{display:grid;gap:12px;margin:20px 0 40px}
.more a{display:block;background:#fff;border-radius:16px;padding:16px 20px;text-decoration:none;color:var(--ink);font-weight:600}
.more a span{display:block;font-weight:400;color:var(--ink2);font-size:15px}
footer{border-top:1px solid var(--line);padding:26px 0 40px;font-size:14px;color:var(--ink3)}footer a{color:var(--ink3)}
"""

def page(title, description, canonical, body, schema, image="https://azai.ca/voicevault/og-v13.jpg", alt="VoiceVault, an AI note taker for Android", kind="article", dates=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/png" href="../icon.png">
<meta property="og:type" content="{kind}">{dates}
<meta property="og:site_name" content="VoiceVault">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{image}">
<meta name="twitter:image:alt" content="{html.escape(alt)}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<style>{CSS}</style>
<script src="/consent.js" defer></script>
</head>
<body>
<div class="wrap">
<nav aria-label="Main"><a class="brand" href="/voicevault/"><img src="../icon.png" width="30" height="30" alt="VoiceVault app icon">VoiceVault</a>
<div class="links"><a href="/voicevault/guides/">Guides</a><a href="/voicevault/">The app</a></div></nav>
<main>{body}</main>
<footer>VoiceVault is made by Kan Canada Trading Corp., British Columbia, Canada · <a href="/voicevault/privacy.html">Privacy policy</a> · <a href="mailto:asoni@kancanada.com">asoni@kancanada.com</a></footer>
</div>
</body>
</html>
"""

def load(path):
    text = open(path).read()
    m = re.match(r"<!--(.*?)-->\s*", text, re.S)
    meta = json.loads(m.group(1)); meta["body"] = text[m.end():]
    meta["slug"] = os.path.splitext(os.path.basename(path))[0]
    return meta

TOPICS = ["Minutes", "Agendas and meeting types", "Follow-ups and action items", "Meeting overload", "Recording on Android",
          "Recording and the law", "Transcribing", "Comparing apps", "Private meetings"]
OLD = {"meeting-minutes-template": "Minutes", "one-on-one-meeting-template": "Agendas and meeting types", "meeting-action-items": "Follow-ups and action items",
       "how-to-take-meeting-notes": "Minutes", "transcribe-meeting-android": "Recording on Android", "record-lecture-android": "Recording on Android",
       "record-meeting-canada-consent": "Recording and the law", "record-meeting-us-consent-laws": "Recording and the law",
       "offline-speech-to-text-android": "Transcribing", "transcribe-interview-android": "Transcribing",
       "keep-meetings-off-the-cloud": "Private meetings", "private-ai-note-taker": "Private meetings", "is-otter-ai-safe": "Private meetings"}

guides = sorted((load(os.path.join(HERE, f)) for f in os.listdir(HERE) if f.endswith(".html")), key=lambda g: (g["order"], g["slug"]))
os.makedirs(OUT, exist_ok=True)
# held.txt lists guides written but not published yet, one slug a line
held = os.path.join(HERE, "held.txt")
held = set(open(held).read().split()) if os.path.exists(held) else set()
guides = [g for g in guides if g["slug"] not in held]
live = {g["slug"]: g for g in guides}
for g in guides: g.setdefault("topic", OLD.get(g["slug"], "Comparing apps"))

def related(g):
    """The guide's own picks first, then others on the same topic. Six at most."""
    picks = [live[s] for s in g.get("related", []) if s in live and s != g["slug"]]
    same = [o for o in guides if o["topic"] == g["topic"] and o is not g and o not in picks]
    i = next((n for n, o in enumerate(same) if o["slug"] > g["slug"]), 0)
    return (picks + same[i:] + same[:i])[:6]

def unlink(text):
    """Drops links to guides that aren't published yet, keeping the words."""
    return re.sub(r'<a href="([a-z0-9-]+)\.html">(.*?)</a>', lambda m: m.group(0) if m.group(1) in live else m.group(2), text, flags=re.S)

SHOTS = {"actions": "VoiceVault on Android showing a meeting's decisions and next steps, each with an owner and a date",
         "followup": "VoiceVault on Android showing a follow-up message drafted from a meeting, ready to edit and send",
         "home": "VoiceVault's home screen on Android, listing what you owe and what you are waiting on",
         "ask": "VoiceVault on Android answering two questions about a meeting, each with the quoted line and its time",
         "lock": "VoiceVault on Android locked, waiting for a fingerprint",
         "overview": "A finished meeting recap in VoiceVault on Android, with an overview, the topics and the decisions"}
SHOT = {"Minutes": "actions", "Follow-ups and action items": "followup", "Meeting overload": "home", "Transcribing": "ask", "Private meetings": "lock", "Recording and the law": "lock"}

def cta(slug, topic=""):
    k = SHOT.get(topic, "overview")
    return (f'<div class="cta"><img src="../img/s-{k}.jpg" width="150" height="334" loading="lazy" alt="{html.escape(SHOTS[k])}"><div><h3>Meeting over. It\'s off your mind.</h3>'
            f'<p>Press record, and VoiceVault remembers what was said, writes it up and drafts the follow-up, on your phone. Free to start, no account.</p>'
            f'<a href="{PLAY.format(slug=slug)}">Get it on Google Play</a></div></div>')

anchor = lambda t: t.lower().replace(" ", "-")
for g in guides:
    # Google cuts titles around 60 characters and descriptions around 155.
    if len(g["title"]) > 60 or len(g["description"]) > 155:
        print(f'too long: {g["slug"]} (title {len(g["title"])}, description {len(g["description"])})')
    url = SITE + g["slug"] + ".html"
    faq = "".join(f"<details><summary>{html.escape(q)}</summary><p>{unlink(a)}</p></details>" for q, a in g["faq"])
    sources = "".join(f'<li><a href="{u}" rel="nofollow noopener">{html.escape(l)}</a></li>' for l, u in g["sources"])
    others = "".join(f'<a href="{o["slug"]}.html">{html.escape(o["h1"])}<span>{html.escape(o["description"])}</span></a>' for o in related(g))
    body = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/voicevault/">VoiceVault</a> › <a href="/voicevault/guides/">Guides</a> › <a href="/voicevault/guides/#{anchor(g["topic"])}">{g["topic"]}</a></nav>'
            f'<article><h1>{html.escape(g["h1"])}</h1><div class="meta">Updated {nice(g.get("updated", UPDATED))} · {g["minutes"]} min read</div>'
            f'<div class="answer"><b>Short answer</b>{g["answer"]}</div>'
            + (f'<p class="disclose">{g["disclose"]}</p>' if g.get("disclose") else "")
            + unlink(g["body"]).replace("<!--CTA-->", cta(g["slug"], g["topic"]))
            + f'<h2>Questions</h2>{faq}'
            + (f'<h2>Sources</h2><ul class="sources">{sources}</ul><p class="note">{g.get("note", "Prices and features were checked on 31 October 2026 and change often; check each provider before you buy.")}</p>' if sources else "")
            + f'</article><h2 style="font-size:24px;margin-top:40px">More guides</h2><div class="more">{others}</div>')
    img = f"https://azai.ca/voicevault/guides/img/{g['slug']}.jpg"
    if not os.path.exists(os.path.join(OUT, "img", g["slug"] + ".jpg")): print("no image:", g["slug"])
    schema = [{"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "description": g["description"],
               "dateModified": max(g.get("updated", UPDATED), g.get("published", "")), "datePublished": g.get("published", g.get("updated", UPDATED)), "mainEntityOfPage": url, "image": {"@type": "ImageObject", "url": img, "width": 1200, "height": 630},
               "inLanguage": "en", "isAccessibleForFree": True, "articleSection": g["topic"], "wordCount": len(re.sub("<[^>]+>", " ", g["body"]).split()),
               "author": ORG, "publisher": ORG,
               **({"citation": [{"@type": "CreativeWork", "name": l, "url": html.unescape(u)} for l, u in g["sources"]]} if g["sources"] else {})},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in g["faq"]]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "VoiceVault", "item": "https://azai.ca/voicevault/"},
                  {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE},
                  {"@type": "ListItem", "position": 3, "name": g["topic"], "item": SITE + "#" + anchor(g["topic"])},
                  {"@type": "ListItem", "position": 4, "name": g["h1"], "item": url}]}]
    open(os.path.join(OUT, g["slug"] + ".html"), "w").write(page(g["title"], g["description"], url, body, schema, img, g["h1"],
        dates=f'\n<meta property="article:published_time" content="{g.get("published", g.get("updated", UPDATED))}">\n<meta property="article:modified_time" content="{max(g.get("updated", UPDATED), g.get("published", ""))}">'))

used = [t for t in TOPICS if any(g["topic"] == t for g in guides)]
items = "".join(f'<h2 id="{anchor(t)}" style="font-size:24px;margin-top:34px">{t}</h2><div class="more">' + "".join(
    f'<a href="{g["slug"]}.html">{html.escape(g["h1"])}<span>{html.escape(g["description"])}</span></a>' for g in guides if g["topic"] == t) + "</div>" for t in used)
topics = '<p class="topics">' + "".join(f'<a href="#{anchor(t)}">{t}</a>' for t in used) + "</p>"
index_body = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/voicevault/">VoiceVault</a> › Guides</nav><article><h1>Meeting notes guides</h1>'
              f'<p>For people whose week is full of meetings: how to remember what was said, write it up and act on it. From the team that makes VoiceVault. '
              f'Where we compare other apps, we say where they\'re the better choice.</p>{topics}</article>{items}{cta("guides-index")}')
open(os.path.join(OUT, "index.html"), "w").write(page("Meeting notes guides for Android | VoiceVault",
     "How to record a meeting, write it up and follow it up on Android, with templates, consent rules and honest comparisons of AI note takers.",
     SITE, index_body, [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Meeting notes guides", "url": SITE, "inLanguage": "en", "publisher": ORG,
       "mainEntity": {"@type": "ItemList", "numberOfItems": len(guides), "itemListElement": [{"@type": "ListItem", "position": n, "name": g["h1"], "url": SITE + g["slug"] + ".html"} for n, g in enumerate((g for t in used for g in guides if g["topic"] == t), 1)]}},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "VoiceVault", "item": "https://azai.ca/voicevault/"}, {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE}]}], kind="website"))
# llms.txt: the guide list between "## VoiceVault guides" and "## Other apps", for AI assistants
lp = os.path.join(HERE, "..", "..", "llms.txt"); l = open(lp).read(); a, z = l.index("## VoiceVault guides"), l.index("## Other apps")
open(lp, "w").write(l[:a] + "## VoiceVault guides\n\n- [All guides](" + SITE + ")\n\n" + "".join(f"### {t}\n\n" + "".join(f"- [{g['h1']}]({SITE}{g['slug']}.html): {g['description']}\n" for g in guides if g["topic"] == t) + "\n" for t in used) + l[z:])
# Sitemap: one entry per published guide
sm = os.path.join(HERE, "..", "..", "sitemap.xml"); x = open(sm).read()
for g in guides:
    u, d = SITE + g["slug"] + ".html", max(g.get("updated", UPDATED), g.get("published", ""))
    if u in x: x = re.sub(rf"(<loc>{re.escape(u)}</loc>\s*<lastmod>)[^<]+", rf"\g<1>{d}", x)
    else: x = x.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>")
open(sm, "w").write(x)
print("built", len(guides), "guides,", len(held), "held")
