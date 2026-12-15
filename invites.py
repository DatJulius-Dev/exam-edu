"""One link grants one exam. Roster matching never starts an account session."""

from access import identify, policy, device_hash
import re
import secrets
import time
import unicodedata
from store import uid, attempt_items, finish

INVALID = "Liên kết đã đóng hoặc không còn hợp lệ. Hãy xin giáo viên đường dẫn mới."


def field(value, size):
    value = unicodedata.normalize("NFC", " ".join(str(value or "").split()))
    if not (
        1 <= len(value) <= size
        and value[0].isalnum()
        and all(
            c.isalnum() or c in " .-'’_()/" or unicodedata.category(c).startswith("M")
            for c in value
        )
    ):
        raise ValueError("Vui lòng kiểm tra lại họ tên và lớp.")
    return value


def resolve(get, token):
    rule = policy(get)
    eid, _, secret = str(token).partition("~")
    if not re.fullmatch(r"[\w.-]+", eid) or not re.fullmatch(r"[\w-]{32}", secret):
        raise ValueError(INVALID)
    exam = get("exam", eid)
    link = get("invite", eid)
    if not (
        exam
        and exam.get("open")
        and exam.get("items")
        and link
        and rule["mode"] == "link"
        and link.get("version") == rule["version"]
        and secrets.compare_digest(link["token"].encode(), token.encode())
    ):
        raise ValueError(INVALID)
    return exam, link


class Invites:
    def invite_info(self, token):
        try:
            with self.tx() as (_, get, _put):
                e, l = resolve(get, token)
                return dict(
                    title=e["title"],
                    subject=e["subject"],
                    minutes=e["durationMinutes"],
                    count=len(e["items"]),
                    classes=l["classes"],
                )
        except ValueError:
            return {"error": INVALID}

    def share(self, k, u, p):
        eid = p["examId"]
        with self.tx() as (_, get, put):
            exam = get("exam", eid)
            if not exam or not (
                u["role"] == "admin"
                or (
                    u["role"] == "teacher"
                    and exam["owner"] == k
                    and any(
                        get("config", "ui")["rolePermissions"]["teacher"].get(x)
                        for x in ("canManageQuestions", "canImportExams")
                    )
                )
            ):
                raise ValueError(
                    "Chỉ quản trị viên hoặc giáo viên sở hữu đề mới được chia sẻ."
                )
            rule = policy(get)
            if rule["mode"] != "link":
                raise ValueError(
                    "Admin đang bật đăng nhập bằng mật khẩu. Hãy giao đề qua tài khoản."
                )
            old = get("invite", eid)
            if old and old.get("version") != rule["version"]:
                old = None
            if p["action"] == "read":
                return old
            if (old or {}).get("token", "") != p.get("previous", ""):
                raise ValueError("Liên kết đã thay đổi. Đóng và mở lại cửa sổ chia sẻ.")
            link = None
            if p["action"] == "create":
                if not exam["open"] or not exam["items"]:
                    raise ValueError("Cần mở đề và thêm câu hỏi trước khi chia sẻ.")
                classes = list(dict.fromkeys(p.get("classes", [])))
                if not p.get("free"):
                    if not classes or not all(get("class", c) for c in classes):
                        raise ValueError(
                            "Chọn ít nhất một lớp hoặc chọn tất cả lớp trong danh sách trường."
                        )
                else:
                    classes = []
                link = dict(
                    version=rule["version"],
                    token=eid + "~" + secrets.token_urlsafe(24),
                    classes=classes,
                )
            elif p["action"] != "revoke":
                raise ValueError(INVALID)
            put("invite", eid, link)
            return link

    def join(self, s, p):
        name = field(p.get("name"), 80)
        cls = field(p.get("cls"), 40)
        device = device_hash(p.get("device"))
        token = s.get("inviteToken", "")
        with self.tx() as (run, get, put):
            e, link = resolve(get, token)
            cls = next(
                (
                    n
                    for n, in run("SELECT k FROM records WHERE kind='class'").fetchall()
                    if n.casefold() == cls.casefold()
                ),
                None,
            )
            if not cls or (link["classes"] and cls not in link["classes"]):
                raise ValueError("Lớp này chưa được giao đề qua liên kết.")
            login, student = identify(run, name, cls, str(p.get("code", "")).strip())
            name = student["name"]
            attempt = login + ":" + e["id"]
            a = get("attempt", attempt)
            if a and a.get("device") != device:
                raise ValueError(
                    "Học sinh đã nộp bài."
                    if "end" in a
                    else "Bài đã mở ở trình duyệt khác. Hãy tiếp tục trên thiết bị ban đầu."
                )
            if a and not a.get("guest"):
                raise ValueError(
                    "Đã có lượt làm bằng tài khoản. Hãy liên hệ giáo viên."
                )
            if not a:
                now = time.time()
                a = dict(
                    nonce=uid(),
                    login=login,
                    guest=True,
                    device=device,
                    name=name,
                    cls=cls,
                    eid=e["id"],
                    title=e["title"],
                    items=attempt_items(e),
                    audio=e.get("listeningScript", ""),
                    rules=get("config", "ui")["settings"],
                    start=now,
                    deadline=now + 60 * e["durationMinutes"],
                    answers={},
                    seq=0,
                    tabs=0,
                )
                put("attempt", attempt, a)
            elif "end" not in a and time.time() >= a["deadline"]:
                finish(a)
                put("attempt", attempt, a)
            s["guest"] = dict(login=login, eid=e["id"], nonce=a["nonce"])
            return a, e
