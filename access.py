"""School-level access policy and one-time roster credentials."""

import json, unicodedata, hashlib, re
from store import user, uid


def fold(s):
    text = " ".join(str(s).casefold().split()).replace("đ", "d")
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def device_hash(raw):
    if not isinstance(raw, str) or not re.fullmatch("[a-f0-9]{48}", raw):
        raise ValueError("Hãy mở lại trang bằng trình duyệt cho phép lưu dữ liệu.")
    return hashlib.sha256(raw.encode()).hexdigest()


def policy(get):
    return get("config", "access") or {"mode": "password", "version": "0"}


def roster(run):
    return {
        k: json.loads(v)
        for k, v in run("SELECT k,v FROM records WHERE kind='user'").fetchall()
    }


def identify(run, name, cls, code):
    matches = [
        (k, v)
        for k, v in roster(run).items()
        if v["role"] == "student"
        and v["active"]
        and v["cls"] == cls
        and fold(v["name"]) == fold(name)
    ]
    if len(matches) > 1:
        matches = [
            (k, v)
            for k, v in matches
            if code and v["code"].casefold() == code.casefold()
        ]
        if len(matches) != 1:
            raise ValueError(
                "Trùng họ tên trong lớp. Hãy nhập thêm mã học sinh chính xác hoặc liên hệ giáo viên."
            )
    if not matches:
        raise ValueError(
            "Họ tên hoặc lớp chưa khớp danh sách được mở quyền. Hãy kiểm tra lại."
        )
    return matches[0]


def import_students(db, login, actor, rows):
    if not rows:
        raise ValueError("Chưa có học sinh.")
    issued = []
    with db.tx() as (run, get, put):
        ui = get("config", "ui")
        if not (
            actor["role"] == "admin"
            or actor["role"] == "teacher"
            and ui["rolePermissions"]["teacher"]["canManageStudents"]
        ):
            raise ValueError("Không có quyền nhập danh sách.")
        users = roster(run)
        classes = {
            c.casefold(): c
            for c, in run("SELECT k FROM records WHERE kind='class'").fetchall()
        }
        seen = set()
        positions = {}
        for row in rows:
            name = " ".join(row["fullName"].split())
            cls = row["className"].strip()
            if not name or not cls or len(name) > 80 or len(cls) > 40:
                raise ValueError("Kiểm tra họ tên và lớp trong tệp.")
            cls = classes.setdefault(cls.casefold(), cls)
            if not get("class", cls):
                put(
                    "class",
                    cls,
                    dict(
                        id="CLS_" + uid(),
                        teacher=row.get("homeroomTeacher") or actor["name"],
                    ),
                )
            positions[cls] = positions.get(cls, 0) + 1
            code = row.get("code", "").strip()
            same = [
                k
                for k, v in users.items()
                if v["role"] == "student"
                and v["cls"] == cls
                and fold(v["name"]) == fold(name)
            ]
            hits = (
                [
                    k
                    for k, v in users.items()
                    if code and v.get("code", "").casefold() == code.casefold()
                ]
                if code
                else same
            )
            if len(hits) > 1 or (not code and any(x in seen for x in same)):
                raise ValueError(
                    "Trùng tên hoặc mã. Hãy cấp MaHS riêng cho từng em trong lớp "
                    + cls
                    + "."
                )
            if hits:
                k = hits[0]
                v = users[k]
                if k in seen or v["role"] != "student" or fold(v["name"]) != fold(name):
                    raise ValueError(
                        "Mã bị trùng hoặc không khớp họ tên. Kiểm tra "
                        + code
                        + " trong lớp "
                        + cls
                        + "."
                    )
                code = v["code"]
                pwd = ""
            else:
                code = code or "HS-" + uid()[:12]
                root = "hs_" + (re.sub("[^a-z0-9]", "", fold(code))[:32] or uid()[:10])
                k = root
                while k in users or get("user", k):
                    k = root + "_" + uid()[:6]
                serial = str(row.get("stt", "")).strip()
                n = int(serial) if re.fullmatch(r"[0-9]{1,9}", serial) else 0
                n = n or positions[cls]
                pwd = f"Hs{n}@1234"
                v = user(name, "student", pwd, cls, code)
                v.update(id="USR_" + uid())
            seen.add(k)
            v.update(
                name=name,
                cls=cls,
                gender=row.get("gender") or v.get("gender", ""),
                dob=row.get("dob") or v.get("dob", ""),
            )
            put("user", k, v)
            users[k] = v
            issued.append(
                {
                    "Lớp": cls,
                    "Mã HS": code,
                    "Họ và tên": name,
                    "Tên đăng nhập": k,
                    "Mật khẩu": pwd,
                    "Trạng thái": "Cấp mới" if pwd else "Giữ mật khẩu cũ",
                }
            )
    return dict(issued=issued, login=login, state=db.state(login))
