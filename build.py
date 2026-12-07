"""Build ../bar.html (+ ../Netlify copies) from:
   bar.template.html  the client's skin (look only: HTML + CSS)  <- the only file you design per client
   bar-engine.js      the shared engine (inlined at {{ENGINE}}) - never edit per client
   games.json "bar"   texts: name, messages, accounts, goal, port
Run:  python source/build.py
Skin placeholders: {{NAME}} {{IDLE}} {{GOAL}} {{MESSAGES}} {{TOP_BADGE}} {{ENGINE}} and the icon symbols {{TT}} {{TT_VB}} ...
Separator between strip items: put  <!--SEP <svg ...>...</svg> -->  anywhere in the skin (default: diamond).
An empty account ("") is left out."""
import json, pathlib, re, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
icons = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))
cfg = json.loads((ROOT / "games.json").read_text(encoding="utf-8-sig"))
bar = cfg["bar"]
s = (HERE / "bar.template.html").read_text(encoding="utf-8")

bar_name = (bar.get("name") or "BRG").strip() or "BRG"
top_badge = '<div class="top-badge"><span class="age-pill">18+</span><span class="warn-text">FUCK BLOOD</span></div>'

m = re.search(r"<!--SEP\s+(.*?)\s*-->", s, re.S)
SEP = m.group(1) if m else '<svg class="sep" viewBox="-10 -10 20 20"><path d="M0,-10 L10,0 L0,10 L-10,0 Z"/><path class="in" d="M0,-4 L4,0 L0,4 L-4,0 Z"/></svg>'
items = [f"    <span>{x}</span>{SEP}" for x in bar.get("messages", [])]
for key, cls, label in (("instagram", "ig", "Instagram"), ("tiktok", "tt", "TikTok"),
                        ("discord", "dc", "Discord"), ("snapchat", "sc", "Snapchat")):
    if bar.get(key):
        items.append(f'    <span class="acc"><svg class="ic {cls}"><use href="#i-{cls}"/></svg><span class="muted">{label}</span>{bar[key]}</span>{SEP}')
if bar.get("support"):
    items.append(f'    <span>☕ <span class="muted" style="margin-left:8px">الدعم</span>{bar["support"]}</span>{SEP}')

BUILD = time.strftime("%Y%m%d%H%M%S")
conf = {
    "port": bar["port"],
    "topic": cfg["relayTopic"],
    "goal": bar["goal"],
    "build": BUILD,
    "key": re.sub(r"\W", "", bar_name.lower()) or "BRG",
}
engine = "<script>window.BAR = %s;\n%s</script>" % (
    json.dumps(conf, ensure_ascii=False),
    (HERE / "bar-engine.js").read_text(encoding="utf-8"),
)
for k, (vb, d) in {"TT": icons["tt"], "DC": icons["dc"], "IG": icons["ig"], "SC": icons["sc"]}.items():
    s = s.replace("{{%s_VB}}" % k, vb).replace("{{%s}}" % k, d)
s = (
    s.replace("{{MESSAGES}}", "\n".join(items))
    .replace("{{NAME}}", bar_name)
    .replace("{{GOAL}}", bar["goal"])
    .replace("{{IDLE}}", cfg.get("idle", "GAMING"))
    .replace("{{TOP_BADGE}}", top_badge)
    .replace("{{ENGINE}}", engine)
)
leftover = re.search(r"\{\{\w*\}\}", s)
assert not leftover, "a placeholder was left in bar.html: " + leftover.group(0)

(ROOT / "bar.html").write_text(s, encoding="utf-8")
(ROOT / "bar-version.txt").write_text(BUILD, encoding="utf-8")
(ROOT / "Netlify").mkdir(exist_ok=True)
(ROOT / "Netlify" / "bar.html").write_text(s, encoding="utf-8")
(ROOT / "Netlify" / "index.html").write_text(s, encoding="utf-8")
print("built bar.html")