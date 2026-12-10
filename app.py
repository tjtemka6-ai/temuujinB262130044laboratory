import json, os, re, math, statistics, secrets, sqlite3, hashlib, hmac, webbrowser, urllib.request
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
WD = os.path.join(BASE, "files"); os.makedirs(WD, exist_ok=True)
if not os.path.exists(os.path.join(WD, "sample.txt")):
    open(os.path.join(WD, "sample.txt"), "w", encoding="utf-8").write(
        "apple banana orange apple egg Ariunaa banana apple umbrella\nhello world python is fun\n")
DB = os.environ.get("DB_PATH", os.path.join(BASE, "users.db"))
def q(sql, args=(), one=False):
    c = sqlite3.connect(DB)
    try:
        r = c.execute(sql, args); out = r.fetchone() if one else r.fetchall(); c.commit(); return out
    finally: c.close()
q("create table if not exists users(name text primary key, salt text, hash text)")
q("create table if not exists sessions(token text primary key, name text)")
def hp(pw, salt): return hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1).hex()
def register(name, pw):
    if not re.fullmatch(r"\w{3,30}", name): return "Нэр 3–30 тэмдэгт (үсэг, тоо, _) байна"
    if len(pw) < 6: return "Нууц үг хамгийн багадаа 6 тэмдэгт байна"
    if q("select 1 from users where name=? collate nocase", (name,), True): return "Энэ нэр бүртгэлтэй байна"
    s = secrets.token_hex(16); q("insert into users values(?,?,?)", (name, s, hp(pw, s))); return None
def check(name, pw):
    r = q("select name,salt,hash from users where name=? collate nocase", (name,), True)
    return r[0] if r and hmac.compare_digest(hp(pw, r[1]), r[2]) else None
T = {}

def task(l, n, title, *fields):
    def d(f): T[(l, n)] = (title, fields, f); return f
    return d

P = lambda f: os.path.join(WD, os.path.basename(f))
R = lambda f: open(P(f), encoding="utf-8").read()
def W(f, s): open(P(f), "w", encoding="utf-8").write(s)
nums = lambda s: [float(x) for x in re.split(r"[,\s;]+", s.strip()) if x]
ints = lambda s: [int(float(x)) for x in re.split(r"[,\s;]+", s.strip()) if x]
words = lambda s: re.findall(r"\w+", s)
F = ("file", "sample.txt")
fmt = lambda v: int(v) if float(v).is_integer() else round(v, 4)

# ---------------- Лекц 8: файл ----------------
@task(8, 1, "Файлын агуулга хуулах", ("src", "sample.txt"), ("dst", "copy.txt"))
def _(a, b): W(b, R(a)); return f"{a} → {b} хуулав ({len(R(b))} тэмдэгт)"
@task(8, 2, "Үг бүрийн эхний үсгийг томоор", F, ("dst", "capital.txt"))
def _(a, b): s = re.sub(r"\b(\w)", lambda m: m.group(1).upper(), R(a)); W(b, s); return s
@task(8, 3, "Тэмдэгт бүрийн ASCII утга", F)
def _(a): return "\n".join(f"{c!r}: {ord(c)}" for c in sorted(set(R(a))))
@task(8, 4, "Тэмдэгт бүрийн давтамж", F)
def _(a): return "\n".join(f"{c!r}: {n}" for c, n in Counter(R(a)).most_common())
@task(8, 5, "Үгийн байрлал", F, ("word", "apple"))
def _(a, w): s = R(a); p = [m.start() for m in re.finditer(r"\b" + re.escape(w) + r"\b", s)]; return f"'{w}' тэмдэгтийн индекс: {p}" if p else "олдсонгүй"
@task(8, 6, "Тэмдэгт орлуулах", F, ("old", "a"), ("new", "A"), ("dst", "char_out.txt"))
def _(a, o, n, b): s = R(a).replace(o, n); W(b, s); return s
@task(8, 7, "Үг орлуулах", F, ("old", "apple"), ("new", "mango"), ("dst", "word_out.txt"))
def _(a, o, n, b): s = re.sub(r"\b" + re.escape(o) + r"\b", n, R(a)); W(b, s); return s
@task(8, 8, "Үгийн давтамж", F, ("word", "apple"))
def _(a, w): return f"'{w}' = {[x.lower() for x in words(R(a))].count(w.lower())} удаа"
@task(8, 9, "Хамгийн цөөн ашигласан үг", F)
def _(a): c = Counter(x.lower() for x in words(R(a))); m = min(c.values()); return f"{m} удаа: " + ", ".join(w for w in c if c[w] == m)
@task(8, 10, "Файлын нэр солих", ("old", "copy.txt"), ("new", "renamed.txt"))
def _(a, b): os.replace(P(a), P(b)); return f"{a} → {b}"
@task(8, 11, "Хавтас, файл үүсгэх", ("folder", "myfolder"), ("file", "new.txt"))
def _(d, f): os.makedirs(P(d), exist_ok=True); open(os.path.join(P(d), os.path.basename(f)), "w", encoding="utf-8").write("шинэ файл"); return f"files/{d}/{f} үүслээ"
@task(8, 12, "Нэр, тэмдэгт, хоосон зай", F)
def _(a): s = R(a); return f"Нэр: {a}\nТэмдэгт: {len(s)}\nХоосон зай: {s.count(' ')}"
@task(8, 13, "Хоёртын формат", F)
def _(a): return " ".join(format(ord(c), "08b") for c in R(a)[:120])
@task(8, 14, "Эгшгээр эхэлсэн үгс", F)
def _(a): v = "aeiouAEIOUаэиоуөүеёюяыАЭИОУӨҮЕЁЮЯЫ"; return ", ".join(w for w in words(R(a)) if w[0] in v)

# ---------------- Лекц 9: функц ----------------
N = ("numbers", "4, 8, 15, 16, 23, 42")
@task(9, 1, "Дундаж", N)
def _(s): return fmt(statistics.mean(nums(s)))
@task(9, 2, "Медиан", N)
def _(s): return fmt(statistics.median(nums(s)))
@task(9, 3, "Стандарт хазайлт", N)
def _(s): x = nums(s); return f"Популяц: {statistics.pstdev(x):.4f}\nСорьц: {statistics.stdev(x):.4f}" if len(x) > 1 else "0"
@task(9, 4, "Хамгийн их тоо", N)
def _(s): return fmt(max(nums(s)))
@task(9, 5, "Хамгийн бага тоо", N)
def _(s): return fmt(min(nums(s)))
@task(9, 6, "Хамгийн их 3 тоо", N)
def _(s): return [fmt(x) for x in sorted(nums(s), reverse=True)[:3]]
@task(9, 7, "Фаренгейт → Цельс", ("fahrenheit", "98.6"))
def _(s): return f"{(float(s) - 32) * 5 / 9:.2f} °C"
@task(9, 8, "Жагсаалтаас хайх", N, ("target", "15"))
def _(s, t): x = nums(s); return f"индекс {x.index(float(t))}" if float(t) in x else "олдсонгүй"
@task(9, 9, "Эрэмбэлэх", N)
def _(s): return [fmt(x) for x in sorted(nums(s))]
@task(9, 10, "Хоёр жагсаалт нэгтгэх", ("list1", "1, 2, 3"), ("list2", "4, 5, 6"))
def _(a, b): return [fmt(x) for x in nums(a) + nums(b)]

# ---------------- Лекц 10: tuple / dict ----------------
PH = {"Apple": 2007, "Samsung": 2009, "Nokia": 1998, "Xiaomi": 2010, "Huawei": 2012}
@task(10, 1, "Хүнсний ногоо хэвлэх", ("khuns", "Байцаа, Гурил, Лууван, мах, Сармис, Манжин, Улаан лооль"), ("ногоо", "Байцаа, Лууван, Сармис, Манжин, Улаан лооль"))
def _(a, b): v = {x.strip().lower() for x in b.split(",")}; return [x.strip() for x in a.split(",") if x.strip().lower() in v]
@task(10, 2, "Сондгой/тэгш тоолох", ("tup1", "1,2,3,4,5,6,7,8,9"))
def _(s): x = ints(s); return f"Тэгш: {sum(i % 2 == 0 for i in x)}, Сондгой: {sum(i % 2 for i in x)}"
@task(10, 3, "Max, min-ээс tup3", ("tup1", "1,2,3,4,5,6,7,8,9"), ("tup2", "22,14,89,23,9,10"))
def _(a, b): x, y = ints(a), ints(b); return tuple([max(x), min(x), max(y), min(y)])
@task(10, 4, "Tuple устгах", ("tup1", "1,2,3"), ("tup2", "4,5,6"))
def _(a, b):
    try: t = tuple(ints(a)); del t[0]
    except TypeError as e: m = f"Элемент устгах боломжгүй: {e}\n"
    return m + "Бүхэлд нь del tup1, del tup2 хийгдлээ."
@task(10, 5, "Брэнд, оныг хэвлэх")
def _(): return "\n".join(f"{k}: {v}" for k, v in PH.items())
@task(10, 6, "Түлхүүрээр утга буцаах", ("key", "Nokia"))
def _(k): return PH.get(k, "Ийм түлхүүр алга")
@task(10, 7, "Элементийн тоо")
def _(): return len(PH)
@task(10, 8, "Брэнд нэр солих", ("old", "Nokia"), ("new", "HMD"))
def _(o, n): d = {(n if k == o else k): v for k, v in PH.items()}; return d

# ---------------- Лекц 12: массив ----------------
M = ("matrix", "3,1,2; 9,8,7; 4,6,5")
mat = lambda s: [ints(r) for r in s.split(";") if r.strip()]
flat = lambda s: [x for r in mat(s) for x in r]
@task(12, 1, "Хоёр массив нийлүүлэх", ("a", "1,2,3"), ("b", "4,5"))
def _(a, b): c = ints(a) + ints(b); return f"{c}\nЭлементийн тоо: {len(c)}"
@task(12, 2, "Хуулж эрэмбэлэх", ("a", "5,2,9,1"))
def _(a): x = ints(a); c = x.copy(); return f"Анхны: {x}\nЭрэмбэлсэн хуулбар: {sorted(c)}"
@task(12, 3, "2D нийлбэр", M)
def _(s): return sum(flat(s))
@task(12, 4, "2D эрэмбэ + сондгой индексийн үржвэр", M)
def _(s): f = sorted(flat(s)); return f"Эрэмбэлсэн: {f}\nҮржвэр: {math.prod(f[1::2])}"
@task(12, 5, "Тэгш индекс хуулж ХИХ", M)
def _(s): e = flat(s)[::2]; return f"Тэгш индекс: {e}\nХИХ: {math.gcd(*e)}"
@task(12, 6, "Цуваа: 3 дахь хичээл солих", ("new", "Python"))
def _(n): c = {"MATH101": "Calculus", "ENG101": "English", "CS101": "Java", "PHY101": "Physics", "ART101": "Art"}; k = list(c)[2]; c[k] = n; return "\n".join(f"{a}  {b}" for a, b in c.items())
DIRTY = "Duration,Date,Pulse,Maxpulse,Calories\n60,2020/12/01,110,130,409.1\n60,2020/12/02,117,145,479.0\n60,,103,135,340.0\n45,2020/12/04,109,175,282.4\n45,2020/12/05,,148,406.0\n60,2020/12/06,102,127,300.0"
def dirty():
    try: return urllib.request.urlopen("https://www.w3schools.com/python/pandas/dirtydata.csv.txt", timeout=5).read().decode()
    except Exception: return DIRTY
def rows():
    import csv, io; return list(csv.DictReader(io.StringIO(dirty())))
@task(12, 7, "CSV: хоосон мөр алгасах")
def _(): return "\n".join(",".join(r.values()) for r in rows() if all(v.strip() for v in r.values()))
@task(12, 8, "CSV: Pulse 100–110", ("min", "100"), ("max", "110"))
def _(a, b): return "\n".join(",".join(r.values()) for r in rows() if r["Pulse"].strip() and float(a) <= float(r["Pulse"]) <= float(b))

# ---------------- Лекц 13: өгөгдлийн дүрслэл ----------------
CSV = """Ariunaa,78,82,85,90,2
Bat,65,70,60,80,1
Chimgee,90,88,92,95,3
Dorj,55,60,58,70,1
Erdene,88,84,86,92,2.5
Ganaa,72,75,70,85,2
Hulan,95,90,93,98,4
Javkhaa,60,65,62,78,1.5
Nomin,85,87,89,93,3
Temuulen,70,68,72,82,2"""
S = []
for l in CSV.split("\n"):
    p = l.split(","); m, e, s = map(float, p[1:4])
    S.append(dict(n=p[0], math=m, eng=e, sci=s, att=float(p[4]), hrs=float(p[5]), avg=round((m + e + s) / 3, 2)))
def corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
@task(13, 1, "Өгөгдөлтэй танилцах")
def _(): return "Суралцагчийн тоо: 10\nStudent — чанарын (нэр)\nMath, English, Science — тоон\nAttendance(%) — тоон (хувиар)\nStudyHours — тоон"
@task(13, 2, "Дундаж оноо тооцох")
def _(): return "\n".join(f"{r['n']:10} {r['avg']}" for r in S)
@task(13, 3, "График сонголт")
def _(): return "1) Bar chart — ангилал (нэр) бүрийн утгыг харьцуулна.\n2) Scatter plot — хоёр тоон хувьсагчийн хамаарал.\n3) Histogram/Line — ирцийн тархалт, ерөнхий хандлага."
@task(13, 4, "График А ба Б байгуулах")
def _(): return {"text": "График А (Bar) ба График Б (Scatter) доор байна.", "charts": [
    {"type": "bar", "title": "Математикийн оноо", "x": "Сурагч", "y": "Оноо", "labels": [r["n"] for r in S], "values": [r["math"] for r in S]},
    {"type": "scatter", "title": "Суралцсан цаг ба дундаж оноо", "x": "StudyHours", "y": "Average", "points": [[r["hrs"], r["avg"], r["n"]] for r in S]}]}
@task(13, 6, "Pie chart яагаад буруу вэ?")
def _(): return "10 сурагчийн оноо нь нийлбэр нь 100% болдог хэсгүүд биш. 10 зүсэм бол харьцуулахад хэцүү.\nPie chart нь бүхлийн хэсгүүдийг (жишээ нь төхөөрөмжийн хувь: 58% / 34% / 8%) 2–5 ангилалтайгаар харуулахад тохиромжтой."
@task(13, 7, "Дүгнэлт")
def _(): a = [r["avg"] for r in S]; hi = max(S, key=lambda r: r["avg"]); lo = min(S, key=lambda r: r["avg"]); return f"Хамгийн өндөр: {hi['n']} ({hi['avg']})\nХамгийн бага: {lo['n']} ({lo['avg']})\nStudyHours–Average корреляц: {corr([r['hrs'] for r in S], a):.3f}\nAttendance–Average корреляц: {corr([r['att'] for r in S], a):.3f}\nХоёулаа 0.9-өөс дээш — хүчтэй эерэг хамаарал. Ирц өндөр байх нь амжилтыг шууд үүсгэдэггүй: бусад хүчин зүйл нөлөөлж болно."

# ---------------- Машин сургалт ----------------
CARS = [("BMW", "red", 5, 99, "Y"), ("Volvo", "black", 7, 86, "Y"), ("VW", "gray", 8, 87, "N"), ("VW", "white", 7, 88, "Y"),
        ("Ford", "white", 2, 111, "Y"), ("VW", "white", 17, 86, "Y"), ("Tesla", "red", 2, 103, "Y")]
@task(14, 1, "Decision Tree таамаг", ("make", "VW"), ("color", "gray"), ("age", "8"), ("speed", "87"), ("algorithm", "tree"))
def _(mk, co, age, sp, alg):
    try:
        from sklearn.tree import DecisionTreeClassifier, export_text
        from sklearn.linear_model import LogisticRegression
        from sklearn.ensemble import RandomForestClassifier
    except ImportError: return "scikit-learn байхгүй. Терминалд: pip install scikit-learn"
    enc = lambda i: {v: k for k, v in enumerate(sorted({r[i] for r in CARS}))}
    em, ec = enc(0), enc(1)
    X = [[em[r[0]], ec[r[1]], r[2], r[3]] for r in CARS]; y = [r[4] for r in CARS]
    model = {"tree": DecisionTreeClassifier(random_state=0), "logistic": LogisticRegression(max_iter=500), "forest": RandomForestClassifier(random_state=0)}[alg].fit(X, y)
    p = model.predict([[em.get(mk, -1), ec.get(co, -1), float(age), float(sp)]])[0]
    out = f"Алгоритм: {alg}\nAutoPass таамаг: {p}\nEncoding: {em} {ec}"
    if alg == "tree": out += "\n\n" + export_text(model, feature_names=["Make", "Color", "Age", "Speed"])
    return out

TITLES = {8: "Лекц 8 — Файл", 9: "Лекц 9 — Функц", 10: "Лекц 10 — Tuple, Dict", 12: "Лекц 12 — Массив, CSV", 13: "Лекц 13 — Өгөгдлийн дүрслэл", 14: "Машин сургалт"}

def catalog():
    c = {}
    for (l, n), (t, f, _) in sorted(T.items()):
        c.setdefault(str(l), {"title": TITLES[l], "tasks": []})["tasks"].append({"n": n, "title": t, "fields": f})
    return c

def run(l, n, vals):
    t, fields, fn = T[(l, n)]
    r = fn(*[vals.get(k, d) for k, d in fields])
    if isinstance(r, dict): return r
    return {"text": r if isinstance(r, str) else str(r)}

def chat(msg):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key: return "AI туслах идэвхгүй байна. Терминалд ANTHROPIC_API_KEY тохируулна уу, эсвэл дээрх холбоосоор өөр AI нээнэ үү."
    body = json.dumps({"model": os.environ.get("AI_MODEL", "claude-sonnet-5-5"), "max_tokens": 800,
                       "system": "Python-ы лабораторийн туслах. Монголоор товч хариул.", "messages": [{"role": "user", "content": msg}]}).encode()
    rq = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    return json.load(urllib.request.urlopen(rq, timeout=60))["content"][0]["text"]

class H(BaseHTTPRequestHandler):
    def send(self, code, data, ctype="application/json", extra=None):
        b = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", ctype + "; charset=utf-8")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def authed(self):
        for c in self.headers.get("Cookie", "").split(";"):
            if c.strip().startswith("t="):
                r = q("select name from sessions where token=?", (c.strip()[2:],), True)
                if r: return r[0]
    def do_GET(self):
        if self.path == "/": return self.send(200, open(os.path.join(BASE, "index.html"), "rb").read(), "text/html")
        if self.path == "/api/tasks" and self.authed(): return self.send(200, catalog())
        self.send(401 if self.path.startswith("/api") else 404, {"error": "unauthorized"})
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
        try:
            if self.path in ("/api/login", "/api/register"):
                name, pw = d.get("user", "").strip(), d.get("password", "")
                if self.path == "/api/register":
                    e = register(name, pw)
                    if e: return self.send(400, {"error": e})
                u = check(name, pw)
                if not u: return self.send(401, {"error": "Нэр эсвэл нууц үг буруу"})
                t = secrets.token_hex(24); q("insert into sessions values(?,?)", (t, u))
                return self.send(200, {"ok": True}, extra={"Set-Cookie": f"t={t}; Path=/; HttpOnly; SameSite=Lax"})
            if not self.authed(): return self.send(401, {"error": "Нэвтэрнэ үү"})
            if self.path == "/api/logout":
                for c in self.headers.get("Cookie", "").split(";"):
                    if c.strip().startswith("t="): q("delete from sessions where token=?", (c.strip()[2:],))
                return self.send(200, {"ok": True})
            if self.path == "/api/run": return self.send(200, run(int(d["lec"]), int(d["n"]), d.get("vals", {})))
            if self.path == "/api/chat": return self.send(200, {"text": chat(d.get("msg", ""))})
        except Exception as e:
            return self.send(200, {"error": f"{type(e).__name__}: {e}"})
        self.send(404, {"error": "not found"})
    def log_message(self, *a): pass

if __name__ == "__main__":
    local = "PORT" not in os.environ
    port = int(os.environ.get("PORT", 8000))
    if local:
        print("Сайт: http://localhost:8000   (Зогсоох: Ctrl+C)")
        webbrowser.open("http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1" if local else "0.0.0.0", port), H).serve_forever()
