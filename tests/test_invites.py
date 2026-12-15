import os
import tempfile
import unittest
from unittest.mock import patch
from backend import Backend


class Session(dict):
    __setattr__ = dict.__setitem__


class LinkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, EDUEXAM_DB=tmp.name + "/test.sqlite")
        env.start()
        self.addCleanup(env.stop)
        self.db = Backend()
        self.db.setup("pw", True)
        self.staff = Session()
        self.call = self.db.dispatch
        self.call(self.staff, "login", dict(username="giaovien", password="Gv@2026!"))
        self.admin = Session()
        self.call(self.admin, "login", dict(username="admin", password="pw"))
        self.row = dict(code="12345", fullName="Huỳnh Hoàng Tiến Đạt", className="11A8")
        self.creds = self.call(self.staff, "roster", dict(rows=[self.row]))["issued"][0]
        self.mode("link")
        self.link = self.share("create", classes=["11A8"])
        self.s = Session(inviteToken=self.link["token"])
        self.entry = dict(name="Huynh Hoang Tien Dat", cls="11A8", device="a" * 48)

    def mode(self, value):
        self.call(self.admin, "mode", dict(mode=value))

    def share(self, action, **options):
        return self.call(
            self.staff, "share", dict(examId="108", action=action, **options)
        )

    def test_permissions(self):
        with self.assertRaises(ValueError):
            self.call(self.staff, "mode", dict(mode="password"))
        with self.assertRaises(ValueError):
            self.call(Session(), "login", dict(username="hs11a8", password="Hs@2026!"))
        with self.assertRaises(ValueError):
            self.call(self.s, "join", dict(self.entry, name="Tên giả"))
        with self.assertRaises(ValueError):
            self.call(self.s, "join", dict(self.entry, cls="12A1"))
        r = self.call(self.s, "join", self.entry)
        self.assertNotIn("correctAnswer", r["run"]["questions"][0])
        self.assertEqual(r["login"], "hs_12345")
        with self.assertRaises(ValueError):
            self.call(self.s, "share", dict(action="read", examId="108"))
        with self.assertRaises(ValueError):
            self.call(self.s, "submit", dict(examId="109", nonce=r["run"]["nonce"]))

    def test_guest(self):
        r = self.call(self.s, "join", self.entry)
        with self.assertRaisesRegex(ValueError, "trình duyệt khác"):
            self.call(
                Session(inviteToken=self.link["token"]),
                "join",
                dict(self.entry, name=self.row["fullName"], device="b" * 48),
            )
        self.assertEqual(
            r["run"]["nonce"], self.call(self.s, "join", self.entry)["run"]["nonce"]
        )
        items = self.db.get("attempt", r["login"] + ":108")["items"]
        answers = {
            q.get("id") or f"108_{i}": q["correctAnswer"] for i, q in enumerate(items)
        }
        result = self.call(
            self.s,
            "submit",
            dict(
                examId="108",
                answers=answers,
                flags={},
                seq=1,
                tabs=0,
                nonce=r["run"]["nonce"],
            ),
        )["result"]
        self.assertEqual(self.db.state("giaovien")["submissions"][0]["score10"], 10)
        self.assertNotIn("score10", result)
        self.assertNotIn("details", result)
        self.assertEqual(
            self.call(self.s, "join", self.entry)["result"]["id"], result["id"]
        )
        self.share("revoke", previous=self.link["token"])
        self.assertTrue(self.db.state("giaovien")["submissions"][0]["viaLink"])
        new = self.share("create", free=True)
        with self.assertRaises(ValueError):
            self.call(self.s, "join", self.entry)
        with self.assertRaises(ValueError):
            self.call(
                Session(inviteToken=new["token"]),
                "join",
                dict(self.entry, device="c" * 48),
            )
        self.assertEqual(len(self.db.all("attempt")), 1)

    def test_import_and_password(self):
        self.mode("password")
        with self.assertRaises(ValueError):
            self.call(self.s, "join", self.entry)
        with self.assertRaises(ValueError):
            self.share("create", free=True)
        row = self.call(self.staff, "roster", dict(rows=[self.row]))["issued"][0]
        self.assertFalse(row["Mật khẩu"])
        account = dict(username=row["Tên đăng nhập"], password=self.creds["Mật khẩu"])
        first, second = Session(), Session()
        for c in (first, second):
            self.call(c, "login", account)
        self.call(first, "start", dict(examId="108", device="e" * 48))
        with self.assertRaises(ValueError):
            self.call(second, "start", dict(examId="108", device="f" * 48))
        self.mode("link")
        with self.assertRaises(ValueError):
            self.call(self.s, "join", self.entry)

    def test_duplicate(self):
        self.call(self.staff, "roster", dict(rows=[dict(self.row, code="67890")]))
        with self.assertRaisesRegex(ValueError, "Trùng họ tên"):
            self.call(self.s, "join", self.entry)
        self.assertEqual(
            self.call(self.s, "join", dict(self.entry, code="67890"))["login"],
            "hs_67890",
        )

    def test_race(self):
        from concurrent.futures import ThreadPoolExecutor

        def enter(device):
            try:
                self.call(
                    Session(inviteToken=self.link["token"]),
                    "join",
                    dict(self.entry, device=device * 48),
                )
                return True
            except ValueError:
                return False

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(enter, "ab")), 1)
        self.assertEqual(len(self.db.all("attempt")), 1)

    def test_initial_password_and_optional_change(self):
        self.mode("password")
        self.assertEqual(self.creds["Mật khẩu"], "Hs1@1234")
        rows = [
            dict(self.row, stt="9"),
            dict(self.row, code="xs2", fullName="Mai An"),
            dict(self.row, code="xs3", fullName="Lan Anh", stt="007"),
            dict(self.row, code="xs4", fullName="Vũ An", className="10A1"),
        ]
        issued = self.call(self.staff, "roster", dict(rows=rows))["issued"]
        self.assertEqual([r["Mật khẩu"] for r in issued],
                         ["", "Hs2@1234", "Hs7@1234", "Hs1@1234"])
        s = Session()
        login = dict(username="hs_12345", password="Hs1@1234")
        profile = self.call(s, "login", login)["state"]["users"][0]
        for pwd in ("", "Rieng@2026"):
            profile["password"] = pwd
            self.call(s, "change", dict(users=[dict(id=profile["id"], value=profile)]))
            if not pwd:
                self.call(Session(), "login", login)
        self.call(self.staff, "roster", dict(rows=[self.row]))
        with self.assertRaises(ValueError):
            self.call(Session(), "login", login)
        self.call(Session(), "login", dict(login, password="Rieng@2026"))
