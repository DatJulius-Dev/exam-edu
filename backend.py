from access import policy, import_students, device_hash
import secrets
import json, time, datetime, re
from store import Store, user, password, verify, uid, allowed, keywords
from exam import MAU, parse, ROOT, score, label

base = json.loads((ROOT / "defaults.json").read_text(encoding="utf8"))


def dt(t):
    return datetime.datetime.fromtimestamp(
        t, datetime.timezone(datetime.timedelta(hours=7))
    ).strftime("%d/%m/%Y %H:%M:%S")


def require(ok, msg="Không đủ quyền thao tác."):
    if not ok:
        raise ValueError(msg)


def key(x):
    require(isinstance(x, str) and re.fullmatch(r"[\w.-]+", x), "Mã không hợp lệ.")
    return x


def questions(items, eid, hide=False):
    out = []
    for i, q in enumerate(items):
        v = dict(q, examId=eid, id=q.get("id") or f"{eid}_{i}")
        if hide:
            for field in (
                "correctAnswer",
                "correctOption",
                "acceptedAnswers",
                "rubricKeywords",
                "explanation",
                "sampleAnswer",
            ):
                v.pop(field, None)
        out.append(v)
    return out


def receipt(a):
    return dict(
        id=a["nonce"],
        studentName=a["name"],
        className=a["cls"],
        submittedAt=dt(a["end"]),
    )


def submission(a, u, show):
    details = []
    essay = 0
    for i, q in enumerate(a["items"]):
        ans = a["answers"].get(str(i))
        if q["type"] == "essay":
            essay += a["marks"][i]
        if show:
            details.append(
                dict(
                    options=q.get("options", []),
                    content=q.get("content", ""),
                    questionId=q.get("id") or f"{a['eid']}_{i}",
                    type=q["type"],
                    maxPoints=q["points"],
                    earnedPoints=a["marks"][i],
                    studentAnswerText=label(q, ans),
                    isCorrect=a["marks"][i] == q["points"],
                    solution=label(
                        q, q.get("correctAnswer", q.get("sampleAnswer", ""))
                    ),
                    explanation=q.get("explanation", ""),
                )
            )
            if q["type"] == "essay":
                hits = keywords(
                    q, ans or "", a.get("rules", {}).get("essayMode") == "SMART_RUBRIC"
                )
                details[-1].update(
                    matchedKeywords=hits,
                    missingKeywords=[
                        x for x in q.get("rubricKeywords", []) if x not in hits
                    ],
                )
    return dict(
        id=a["nonce"],
        examId=a["eid"],
        viaLink=bool(a.get("guest")),
        studentId=u,
        studentName=a["name"],
        className=a["cls"],
        submittedAt=dt(a["end"]),
        durationSeconds=int(a["end"] - a["start"]),
        tabSwitchCount=a["tabs"],
        objectiveScore=round(sum(a["marks"]) - essay, 3),
        autoEssayScore=essay,
        totalScore=sum(a["marks"]),
        maxScore=sum(q["points"] for q in a["items"]),
        score10=score(a),
        teacherComment=a.get("note", "Đã chấm tự động"),
        gradedByTeacher="note" in a,
        details=details,
    )


from invites import Invites


class Backend(Invites, Store):
    def setup(self, secret, demo):
        self.init(secret, demo)
        with self.tx() as (_, get, put):
            if not get("config", "ui"):
                put(
                    "config",
                    "ui",
                    dict(
                        settings=base["settings"],
                        rolePermissions=base["rolePermissions"],
                    ),
                )
                if demo:
                    for n in base["studyNotes"]:
                        put("studyNotes", n["id"], n)

            # One-time upgrade for existing demo databases. Never refill a reset database.
            if demo and not get("config", "samples11"):
                if not get("class", "11A8"):
                    put("class", "11A8", {"teacher": "Giáo viên mẫu"})
                if not get("user", "hs11a8"):
                    put(
                        "user",
                        "hs11a8",
                        user("Học sinh 11A8", "student", "Hs@2026!", "11A8", "HS11A8"),
                    )
                for eid, title, name, classes in [
                    ("108", "Earth Hour Campaign", "11A8_108.xlsx", ["11A8"]),
                    ("109", "ASEAN Youth Leadership Forum", "11A8_109.xlsx", ["11A8"]),
                    ("CHUM01", "Tiếng Anh và KHTN", "Mau_Chum.txt", ["11A8", "10A1"]),
                ]:
                    if get("exam", eid):
                        continue
                    items = parse((MAU / name).read_bytes(), name)
                    put(
                        "exam",
                        eid,
                        dict(
                            id=eid,
                            title=f"{eid} · {title}",
                            classes=classes,
                            subject="Liên môn" if eid == "CHUM01" else "Tiếng Anh 11",
                            durationMinutes=10 if eid == "CHUM01" else 30,
                            items=items,
                            owner="giaovien" if get("user", "giaovien") else "admin",
                            open=True,
                            shuffleOptions=True,
                        ),
                    )
                put("config", "samples11", True)

    def reset_system(self, login, payload):
        require(
            login == "admin" and payload.get("confirm") == "XOA TAT CA",
            "Xác nhận chưa đúng.",
        )
        with self.tx() as (run, get, put):
            account = get("user", login)
            require(
                account
                and account["role"] == "admin"
                and verify(account, payload.get("password", "")),
                "Mật khẩu quản trị chưa đúng.",
            )
            run("DELETE FROM records")
            put("user", "admin", user(account["name"], "admin", payload["password"]))
            settings = base["settings"]
            put(
                "config",
                "ui",
                dict(settings=settings, rolePermissions=base["rolePermissions"]),
            )
            put(
                "config",
                "school",
                dict(
                    title=settings["schoolName"],
                    review=settings["allowStudentViewSolutions"],
                    retake=settings["allowStudentRetake"],
                ),
            )
            put("config", "samples11", True)

    def settings(self):
        data = self.get("config", "ui")
        data["accessMode"] = policy(self.get)["mode"]
        data["sheetConnection"] = dict(
            isAuthorized=True, accountEmail="PostgreSQL" if self.url else "SQLite"
        )
        return data

    def classes(self):
        return [
            dict(
                id=c.get("id", "CLS_" + name),
                name=name,
                homeroomTeacher=c.get("teacher", ""),
                note=c.get("note", ""),
            )
            for name, c in self.all("class").items()
        ]

    def profile(self, k, u, ids):
        c = u["cls"]
        return dict(
            id=u.get("id", k),
            code=u["code"] or k,
            username=k,
            password="",
            fullName=u["name"],
            role=u["role"],
            className=c,
            classId=ids.get(c, ""),
            classIds=u.get(
                "classIds",
                (
                    [ids[c]]
                    if c in ids
                    else list(ids.values()) if u["role"] != "student" else []
                ),
            ),
            gender=u.get("gender", "Nam"),
            dob=u.get("dob", ""),
            status="ACTIVE" if u["active"] else "LOCKED",
            allowedExams=u["extra"],
        )

    def state(self, login):
        data = self.settings()
        classes = self.classes()
        ids = {c["name"]: c["id"] for c in classes}
        u = self.get("user", login)
        require(u and u["active"])
        staff = u["role"] != "student"
        users = self.all("user") if staff else {login: u}
        people = [self.profile(k, v, ids) for k, v in users.items()]
        for c in classes:
            c["studentCount"] = sum(
                p["role"] == "student" and p["classId"] == c["id"] for p in people
            )
        exams = []
        qs = []
        subs = []
        for eid, e in self.all("exam").items():
            if not staff and not allowed(e, u):
                continue
            exams.append(
                dict(
                    id=eid,
                    title=e["title"],
                    subject=e["subject"],
                    shuffleOptions=bool(e.get("shuffleOptions")),
                    durationMinutes=e["durationMinutes"],
                    status="OPEN" if e["open"] else "CLOSED",
                    classIds=[ids[c] for c in e["classes"] if c in ids],
                    creatorId=users.get(e["owner"], {}).get("id", e["owner"]),
                    createdBy=e["owner"],
                    creatorName=e.get("creatorName", e["owner"]),
                    createdAt=e.get("createdAt", ""),
                    listeningScript=e.get("listeningScript", ""),
                )
            )
            qs.extend(questions(e["items"], eid, not staff))
        show = staff or (
            data["settings"]["allowStudentViewSolutions"]
            and data["rolePermissions"]["student"]["canViewSolutions"]
        )
        for k, a in sorted(
            self.all("attempt", "" if staff else login + ":").items(),
            key=lambda kv: -kv[1]["start"],
        ):
            if "end" not in a and time.time() >= a["deadline"]:
                a = self.save(k)
            if "end" in a:
                sub = submission(
                    a, users.get(a["login"], {}).get("id", a["login"]), show
                )
                subs.append(sub)
        data.update(
            users=people,
            classes=classes,
            questions=qs,
            exams=exams,
            submissions=subs,
            logs=(
                list(self.all("logs").values())[::-1][:500]
                if u["role"] == "admin"
                else []
            ),
            studyNotes=list(self.all("studyNotes").values())[::-1],
            cheatAlerts=self.alerts(u, login),
        )
        return data

    def alerts(self, u, login):
        return [
            a
            for a in reversed(list(self.all("cheatAlerts").values()))
            if u["role"] != "student" or a["studentId"] == u.get("id", login)
        ]

    def change(self, login, u, p):
        admin = u["role"] == "admin"
        staff = u["role"] != "student"
        profile_id = u.get("id", login)
        ui = self.get("config", "ui")
        perms = ui["rolePermissions"]["teacher"]
        names = {c["id"]: c["name"] for c in self.classes()}
        users = (
            {v.get("id", k): k for k, v in self.all("user").items()}
            if staff
            else {profile_id: login}
        )
        with self.tx() as (run, get, put):
            for typ in ["settings", "rolePermissions"]:
                if (
                    typ == "settings"
                    and staff
                    and not admin
                    and "maxCheatWarnings" in p.get(typ, {})
                ):
                    ui["settings"]["maxCheatWarnings"] = p[typ]["maxCheatWarnings"]
                    put("config", "ui", ui)
                if typ in p and admin:
                    ui[typ] = p[typ]
                    put("config", "ui", ui)
                    put(
                        "config",
                        "school",
                        dict(
                            title=ui["settings"]["schoolName"],
                            review=ui["settings"]["allowStudentViewSolutions"],
                            retake=ui["settings"]["allowStudentRetake"]
                            and ui["rolePermissions"]["student"]["canRetake"],
                        ),
                    )
            for change in p.get("classes", []):
                require(admin or staff and perms["canManageStudents"])
                cid = key(change["id"])
                old = names.get(cid)
                c = change["value"]
                if old and (not c or c["name"] != old):
                    new_name = c["name"] if c else ""
                    require(
                        not new_name or not get("class", new_name),
                        "Tên lớp đã tồn tại.",
                    )
                    for kind in ("exam", "user"):
                        for (record_id,) in run(
                            "SELECT k FROM records WHERE kind=? ORDER BY k", (kind,)
                        ).fetchall():
                            record = get(kind, record_id)
                            if kind == "exam" and old in record["classes"]:
                                record["classes"] = [
                                    new_name if n == old else n
                                    for n in record["classes"]
                                    if n != old or new_name
                                ]
                                put(kind, record_id, record)
                            if kind == "user" and record.get("cls") == old:
                                record["cls"] = new_name
                                put(kind, record_id, record)
                    names.pop(cid, None)
                    put("class", old, None)
                if c:
                    names[cid] = c["name"]
                    put(
                        "class",
                        c["name"],
                        dict(
                            id=cid, teacher=c["homeroomTeacher"], note=c.get("note", "")
                        ),
                    )
            for change in p.get("users", []):
                i = key(change["id"])
                v = change["value"]
                old = users.get(i)
                obj = get("user", old) if old else None
                own = i == profile_id
                if own and not staff and v:
                    require(
                        v["fullName"] == obj["name"],
                        "Hãy liên hệ giáo viên để sửa họ tên trong danh sách.",
                    )
                if not own:
                    require(
                        admin
                        or staff
                        and perms["canManageStudents"]
                        and (not obj or obj["role"] == "student")
                        and (not v or v["role"] == "student")
                    )
                if not v:
                    require(not own)
                    if old:
                        put("user", old, None)
                    continue
                k = v["username"].strip().lower()
                require(
                    k and ":" not in k and (old == k or not get("user", k)),
                    "Tài khoản đã tồn tại.",
                )
                if obj:
                    require(k == old, "Tên đăng nhập đã cấp cần được giữ nguyên.")
                if not obj:
                    require(v.get("password"), "Nhập mật khẩu ban đầu.")
                    obj = user(v["fullName"], v["role"], v["password"])
                elif v.get("password"):
                    obj["hash"] = password(v["password"])
                obj.update(
                    id=i,
                    name=v["fullName"],
                    gender=v.get("gender", ""),
                    dob=v.get("dob", ""),
                )
                if staff:
                    if not own:
                        obj["role"] = v["role"]
                    obj.update(
                        code=v["code"],
                        active=v["status"] == "ACTIVE",
                        cls=names.get(v.get("classId"), v.get("className", "")),
                        extra=v.get("allowedExams", []),
                        classIds=v.get("classIds", []),
                    )
                put("user", k, obj)
            for change in p.get("exams", []):
                require(
                    admin
                    or staff
                    and (perms["canManageQuestions"] or perms["canImportExams"])
                )
                i = key(change["id"])
                e = change["value"]
                prev = get("exam", i)
                require(
                    admin or not prev or prev["owner"] == login,
                    "Chỉ người tạo đề hoặc quản trị viên có thể sửa đề.",
                )
                if not e:
                    put("invite", i, None)
                    put("exam", i, None)
                    continue
                for q in e["items"]:
                    key(q["id"])
                    if q.get("type") == "mcq" and e.get("status") == "OPEN":
                        answer = q.get("correctAnswer")
                        require(
                            type(answer) is int
                            and 0 <= answer < len(q.get("options", [])),
                            "Đề thiếu đáp án. Hãy lưu nháp và duyệt trước khi mở.",
                        )
                e.update(
                    owner=prev["owner"] if prev else login,
                    classes=[names[c] for c in e["classIds"] if c in names],
                    open=e.get("status") == "OPEN",
                )
                put("exam", i, e)
            for typ in ["studyNotes", "logs", "cheatAlerts"]:
                for change in p.get(typ, []):
                    i = key(change["id"])
                    v = change["value"]
                    if not v and not admin:
                        continue
                    if typ == "studyNotes":
                        require(staff)
                    if typ == "logs" and v:
                        v.update(
                            actorUsername=login, actorName=u["name"], role=u["role"]
                        )
                    if typ == "cheatAlerts" and not staff:
                        require(v and v["studentId"] == profile_id)
                        saved = get(typ, i)
                        if saved:
                            saved["acknowledgedByStudent"] = v.get(
                                "acknowledgedByStudent", False
                            )
                            v = saved
                    put(typ, i, v)
        for change in p.get("submissions", []):
            require(admin or staff and perms["canGradeEssays"])
            v = change["value"]
            for k, a in self.all("attempt").items():
                if a["nonce"] != change["id"] or not v:
                    continue
                essay = [j for j, q in enumerate(a["items"]) if q["type"] == "essay"]
                maximum = sum(a["items"][j]["points"] for j in essay)
                val = float(v["autoEssayScore"])
                require(0 <= val <= maximum, "Điểm tự luận vượt điểm tối đa.")
                for j in essay:
                    a["marks"][j] = val * a["items"][j]["points"] / maximum
                a["note"] = v["teacherComment"]
                self.put("attempt", k, a)
                break

    def dispatch(self, s, op, p):
        if "inviteToken" in s:
            if op == "join":
                a, e = self.join(s, p)
                if "end" in a:
                    return dict(result=receipt(a))
                exam = dict(
                    id=e["id"],
                    title=a["title"],
                    subject=e["subject"],
                    durationMinutes=e["durationMinutes"],
                    listeningScript=a["audio"],
                    status="OPEN",
                    classIds=[],
                )
                ui = self.settings()
                return dict(
                    login=a["login"],
                    name=a["name"],
                    cls=a["cls"],
                    exam=exam,
                    permissions=ui["rolePermissions"]["student"],
                    run=self.run_data(a),
                )
            g = s.get("guest")
            require(
                g and op in ("draft", "submit", "alerts", "change"),
                "Hãy mở lại liên kết đề.",
            )
            k = g["login"]
            eid = g["eid"]
            a = self.get("attempt", k + ":" + eid)
            require(a and a["nonce"] == g["nonce"] and a.get("guest"))
            student = self.get("user", k)
            require(
                student and student["active"] and student["role"] == "student",
                "Tài khoản đã khóa.",
            )
            u = dict(role="student", id=k, name=a["name"])
            if op == "alerts":
                return self.alerts(u, k)
            if op == "change":
                # Only allow this guest's proctor alerts, never user or grade edits.
                for change in p.get("cheatAlerts", []):
                    v = change["value"]
                    require(v and v.get("studentId") == k)
                    v.update(
                        studentName=a["name"],
                        className=a["cls"],
                        examId=eid,
                        examTitle=a["title"],
                    )
                    change["id"] = key(change["id"])
                    old = self.get("cheatAlerts", change["id"])
                    require(not old or old["studentId"] == k)
                self.change(k, u, dict(cheatAlerts=p.get("cheatAlerts", [])))
                return {}
            require(p.get("examId") == eid and p.get("nonce") == a["nonce"])
            return self.save_answers(k, u, eid, p, op, guest=True)
        if op == "logout":
            s.pop("login", None)
            s.pop("auth", None)
            return {}
        if op in ("login", "signup"):
            k = p["username"].strip().lower()
            if op == "signup":
                cls = next((c for c in self.classes() if c["id"] == p["classId"]), None)
                require(
                    k and ":" not in k and cls and p["password"] and p["fullName"],
                    "Kiểm tra thông tin đăng ký.",
                )
                v = user(
                    p["fullName"],
                    "student",
                    p["password"],
                    cls["name"],
                    "HS-" + uid()[:6],
                )
                v.update(
                    id="USR_" + uid(),
                    gender=p["gender"],
                    dob=p["dob"],
                    active=False,
                )
                require(self.add_user(k, v), "Tên đăng nhập đã tồn tại.")
                if not v["active"]:
                    return dict(waiting=True)
            u = self.get("user", k)
            require(
                verify(u, p["password"]) and u["active"],
                "Kiểm tra tài khoản, mật khẩu hoặc trạng thái cấp quyền.",
            )
            if u["role"] == "student":
                require(
                    policy(self.get)["mode"] == "password",
                    "Trường đang dùng link. Hãy mở đường dẫn giáo viên gửi.",
                )
            s.login = k
            s.auth = u["hash"]
        k = s.get("login")
        u = self.get("user", k) if k else None
        require(
            u and u["active"] and u["hash"] == s.get("auth"), "Vui lòng đăng nhập lại."
        )
        if op == "mode":
            require(u["role"] == "admin" and p["mode"] in ("password", "link"))
            with self.tx() as (_, get, put):
                get("config", "ui")
                if policy(get)["mode"] != p["mode"]:
                    put("config", "access", dict(mode=p["mode"], version=uid()))
            return {"mode": p["mode"]}
        if op == "ackRoster":
            return {}
        if op == "roster":
            return import_students(self, k, u, p["rows"])
        if u["role"] == "student" and op not in ("draft", "submit", "alerts", "change"):
            require(
                policy(self.get)["mode"] == "password",
                "Trường đang dùng link. Hãy mở đường dẫn giáo viên gửi.",
            )
        if op == "parseWord":
            from word_import import upload_word

            require(
                u["role"] == "admin"
                or (
                    u["role"] == "teacher"
                    and self.settings()["rolePermissions"]["teacher"]["canImportExams"]
                )
            )
            return upload_word(p.get("data"))
        if op == "share":
            return self.share(k, u, p)
        if op == "reset":
            require(u["role"] == "admin")
            self.reset_system(k, p)
            s.pop("login", None)
            s.pop("auth", None)
            s.pop("initial", None)
            return {"reset": True}
        if op == "change":
            self.change(k, u, p)
            s.auth = self.get("user", k)["hash"]
            return {}
        if op == "alerts":
            return self.alerts(u, k)
        if op in ("login", "signup", "refresh"):
            return dict(login=k, state=self.state(k))
        eid = key(p["examId"])
        if op == "preview":
            require(u["role"] in ("teacher", "admin"))
            from store import attempt_items

            e = self.get("exam", eid)
            require(e)
            return dict(questions=questions(attempt_items(e), eid))
        if op == "start":
            require(u["role"] == "student")
            device = device_hash(
                p.get("device") or s.setdefault("device", secrets.token_hex(24))
            )
            a = self.get("attempt", self.start(k, eid, device))
            s.setdefault("started", {})[eid] = a["nonce"]
            return self.run_data(a)
        require(
            u["role"] == "student"
            and s.get("started", {}).get(eid) == p.get("nonce")
            and p.get("nonce")
        )
        return self.save_answers(k, u, eid, p, op)

    def run_data(self, a):
        eid = a["eid"]
        return dict(
            nonce=a["nonce"],
            questions=questions(a["items"], eid, True),
            answers=a["answers"],
            flags=a.get("flags", {}),
            tabs=a["tabs"],
            seq=a["seq"],
            remaining=max(0, a["deadline"] - time.time()),
        )

    def save_answers(self, k, u, eid, p, op, guest=False):
        if op in ("draft", "submit"):
            a = self.get("attempt", k + ":" + eid)
            require(a and a["nonce"] == p["nonce"])
            answers = {}
            for i, q in enumerate(a["items"]):
                val = p["answers"].get(q.get("id") or f"{eid}_{i}")
                if val is None:
                    continue
                if q["type"] == "tf_group":
                    require(isinstance(val, list))
                    val = {
                        str(j): v for j, v in enumerate(val[:4]) if isinstance(v, bool)
                    }
                elif q["type"] in ("mcq", "listening_tf"):
                    require(type(val) == int and 0 <= val < len(q["options"]))
                else:
                    val = str(val)[:24000]
                answers[str(i)] = val
            a = self.save(
                k + ":" + eid,
                dict(
                    answers=answers,
                    seq=p["seq"],
                    nonce=p["nonce"],
                    tabs=p["tabs"],
                    flags=p["flags"],
                    submit=op == "submit",
                ),
            )
            if "end" in a:
                if guest:
                    return dict(result=receipt(a))
                ui = self.settings()
                return dict(
                    result=submission(
                        a,
                        u.get("id", k),
                        not guest
                        and ui["settings"]["allowStudentViewSolutions"]
                        and ui["rolePermissions"]["student"]["canViewSolutions"],
                    )
                )
            require(op != "submit", "Bài đang mở ở cửa sổ khác. Hãy tải lại trang.")
            return {}
        raise ValueError("Thao tác chưa hỗ trợ.")
