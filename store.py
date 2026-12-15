import time, os, hashlib, hmac, sqlite3, json, uuid, math, unicodedata
from random import SystemRandom
from contextlib import contextmanager
from exam import MAU, ROOT, grade, parse


def attempt_items(exam):
    """Shuffle once before persisting the attempt. Keep the master key intact."""
    if not exam.get("shuffleOptions"):
        return exam["items"]
    rng = SystemRandom()
    out = []
    for source in exam["items"]:
        q = source.copy()
        if (
            q["type"] == "mcq"
            and q.get("correctAnswer") is not None
            and len(q.get("options", [])) == 4
        ):
            order = list(range(4))
            while order == list(range(4)):
                rng.shuffle(order)
            q["options"] = [source["options"][i] for i in order]
            q["correctAnswer"] = order.index(source["correctAnswer"])
        out.append(q)
    return out


def uid():
    return uuid.uuid4().hex


def password(p, salt=None):
    salt = salt or os.urandom(16).hex()
    return (
        salt
        + ":"
        + hashlib.pbkdf2_hmac("sha256", p.encode(), bytes.fromhex(salt), 600000).hex()
    )


def verify(u, p):
    return bool(
        u and hmac.compare_digest(password(p, u["hash"].split(":")[0]), u["hash"])
    )


def user(name, role, p, cls="", code=""):
    return dict(
        name=name,
        role=role,
        hash=password(p),
        cls=cls,
        code=code,
        active=True,
        extra=[],
    )


def allowed(e, u):
    return (
        u["active"]
        and e["open"]
        and (u["cls"] in e["classes"] or e["id"] in u["extra"])
    )


def keywords(q, text, smart):
    def clean(v):
        s = str(v).lower()
        if not smart:
            return s
        return "".join(
            c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)
        ).replace("đ", "d")

    return [x for x in q.get("rubricKeywords", []) if clean(x) in clean(text)]


def finish(a):
    a["marks"] = grade(a["items"], a["answers"])
    rules = a.get("rules", {})
    for i, q in enumerate(a["items"]):
        pts = q["points"]
        v = a["answers"].get(str(i))
        if (
            q["type"] == "tf_group"
            and pts != 1
            and rules.get("tfScoringRule") == "PROGRESSIVE"
        ):
            matches = sum(
                (v or {}).get(str(j)) is x for j, x in enumerate(q["correctAnswer"])
            )
            a["marks"][i] = round(pts * [0, 0.1, 0.25, 0.5, 1][matches], 2)
        if q["type"] == "essay" and v and v.strip():
            hits = keywords(q, v, rules.get("essayMode") == "SMART_RUBRIC")
            words = len(v.split())
            ratio = len(hits) / max(1, len(q.get("rubricKeywords", [])))
            a["marks"][i] = min(
                pts,
                math.floor(
                    pts
                    * ratio
                    * (1 if words >= 18 else 0.9 if words >= 8 else 0.75)
                    * 4
                    + 0.5
                )
                / 4,
            )
    a["end"] = min(time.time(), a["deadline"])


class Store:
    def __init__(self, url=""):
        self.url = url
        self.filename = "edu.sqlite"

    @contextmanager
    def tx(self):
        if self.url:
            import psycopg

            c = psycopg.connect(self.url, connect_timeout=10)
        else:
            c = sqlite3.connect(
                os.getenv("EDUEXAM_DB", str(ROOT / self.filename)), timeout=20
            )
            c.execute("BEGIN IMMEDIATE")

        def run(sql, args=()):
            return c.execute(sql.replace("?", "%s") if self.url else sql, args)

        def get(kind, k):
            r = run(
                "SELECT v FROM records WHERE kind=? AND k=?"
                + (" FOR UPDATE" if self.url else ""),
                (kind, k),
            ).fetchone()
            return json.loads(r[0]) if r else None

        def put(kind, k, v):
            if v is None:
                run("DELETE FROM records WHERE kind=? AND k=?", (kind, k))
            else:
                run(
                    "INSERT INTO records(kind,k,v) VALUES (?,?,?) ON CONFLICT(kind,k) DO UPDATE SET v=excluded.v",
                    (kind, k, json.dumps(v, ensure_ascii=False)),
                )

        try:
            yield run, get, put
            c.commit()
        except BaseException:
            c.rollback()
            raise
        finally:
            c.close()

    def all(self, kind, prefix=""):
        with self.tx() as (run, _, __):
            return {
                k: json.loads(v)
                for k, v in run(
                    "SELECT k,v FROM records WHERE kind=? AND substr(k,1,?)=?",
                    (kind, len(prefix), prefix),
                )
            }

    def get(self, kind, k):
        with self.tx() as (_, get, __):
            return get(kind, k)

    def put(self, kind, k, v):
        with self.tx() as (_, __, put):
            put(kind, k, v)

    def add_user(self, login, record):
        with self.tx() as (run, _, __):
            return (
                run(
                    "INSERT INTO records(kind,k,v) VALUES (?,?,?) ON CONFLICT(kind,k) DO NOTHING",
                    ("user", login, json.dumps(record)),
                ).rowcount
                == 1
            )

    def init(self, secret, demo):
        self.filename = "edu_demo.sqlite" if demo else "edu.sqlite"
        with self.tx() as (run, get, put):
            run(
                "CREATE TABLE IF NOT EXISTS records(kind TEXT,k TEXT,v TEXT NOT NULL, PRIMARY KEY(kind,k))"
            )
            if get("user", "admin"):
                return
            put("user", "admin", user("Quản trị viên", "admin", secret))
            put(
                "config",
                "school",
                dict(title="Trường THPT Tân Trụ", review=True, retake=False),
            )
            if not demo:
                return
            for cls in ["10A1", "10A2", "11B1", "12A1", "12A2"]:
                put("class", cls, {"teacher": "Giáo viên mẫu"})
            put("user", "giaovien", user("Giáo viên mẫu", "teacher", "Gv@2026!"))
            for login, cls in [("hs01", "10A1"), ("hs02", "12A1"), ("hs03", "10A2")]:
                put(
                    "user",
                    login,
                    user(
                        "Học sinh " + login[-2:],
                        "student",
                        "Hs@2026!",
                        cls,
                        login.upper(),
                    ),
                )
            exams = json.loads((MAU / "de_cu.json").read_text(encoding="utf8"))
            for typ, title, classes in [
                ("KHTN", "Nước, khí và lũy thừa", ["10A1"]),
                ("Tieng_Anh", "Synonyms & Antonyms", ["10A1", "12A1"]),
            ]:
                f = MAU / ("Mau_" + typ + ".xlsx")
                exams.append(
                    dict(
                        id=typ,
                        title=title,
                        subject=typ.replace("_", " "),
                        classes=classes,
                        items=parse(f.read_bytes(), f.name),
                        durationMinutes=10,
                    )
                )
            for e in exams:
                e.update(owner="giaovien", open=True)
                put("exam", e["id"], e)

    def start(self, login, eid, device=None):
        k = login + ":" + eid
        with self.tx() as (_, get, put):
            u = get("user", login)
            e = get("exam", eid)
            if not e or not allowed(e, u):
                raise ValueError("Đề chưa mở hoặc bạn chưa được giao đề.")
            a = get("attempt", k)
            if a and a.get("guest"):
                raise ValueError("Học sinh đã có lượt làm qua link.")
            if a and not a.get("end"):
                if a.get("device") and a["device"] != device:
                    raise ValueError("Bài đang mở ở trình duyệt khác.")
                if device and not a.get("device"):
                    a["device"] = device
                    put("attempt", k, a)
                return k
            if a:
                if not get("config", "school")["retake"]:
                    raise ValueError("Đã nộp bài.")
                put("attempt", k + ":" + a["nonce"], a)
            now = time.time()
            put(
                "attempt",
                k,
                dict(
                    nonce=uid(),
                    device=device,
                    rules=(get("config", "ui") or {}).get("settings", {}),
                    login=login,
                    name=u["name"],
                    cls=u["cls"],
                    eid=eid,
                    title=e["title"],
                    items=attempt_items(e),
                    audio=e.get("listeningScript", ""),
                    start=now,
                    deadline=now + 60 * e["durationMinutes"],
                    answers={},
                    seq=0,
                    tabs=0,
                ),
            )
        return k

    def save(self, k, msg=None):
        with self.tx() as (_, get, put):
            a = get("attempt", k)
            if not a or a.get("end"):
                return a
            now = time.time()
            if (
                msg
                and msg.get("nonce") == a["nonce"]
                and msg["seq"] > a["seq"]
                and now <= a["deadline"] + 2
            ):
                a.update(
                    seq=msg["seq"],
                    answers=msg["answers"],
                    tabs=msg["tabs"],
                    flags=msg.get("flags", {}),
                )
                if msg.get("submit"):
                    finish(a)
            if now >= a["deadline"] and not a.get("end"):
                finish(a)
            put("attempt", k, a)
            return a
