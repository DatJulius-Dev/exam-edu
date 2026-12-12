import os, tempfile, unittest, itertools
from exam import MAU, grade, score, parse, rich, rows
from store import Store, allowed, verify


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = os.getenv("EDUEXAM_DB")
        os.environ["EDUEXAM_DB"] = cls.tmp.name + "/test.sqlite"
        cls.db = Store()
        cls.db.init("test", True)

    @classmethod
    def tearDownClass(cls):
        if cls.old:
            os.environ["EDUEXAM_DB"] = cls.old
        else:
            os.environ.pop("EDUEXAM_DB", None)
        cls.tmp.cleanup()

    def test_catalog(self):
        exams = self.db.all("exam")
        self.assertEqual(len(exams), 7)
        for e in exams.values():
            qs = e["items"]
            answers = {}
            for i, q in enumerate(qs):
                v = q.get("correctAnswer")
                if q["type"] == "tf_group":
                    v = {str(j): x for j, x in enumerate(v)}
                elif q["type"] == "essay":
                    v = " ".join(q["rubricKeywords"])
                elif isinstance(v, list):
                    v = v[0]
                answers[str(i)] = v
            self.assertEqual(
                score(dict(items=qs, marks=grade(qs, answers))), 10, e["title"]
            )

    def test_roster(self):
        f = MAU / "Mau_Danh_sach_lop.xlsx"
        self.assertEqual(len(rows(f.read_bytes(), f.name)), 2)

    def test_formats(self):
        self.assertIn("<sub>2</sub>", rich("H2O"))
        self.assertIn("<sup>4</sup>", rich("2^4"))
        self.assertNotIn("<script>", rich("<script>alert(1)</script>"))
        f = MAU / "Mau_Chum.txt"
        qs = parse(f.read_bytes(), f.name)
        self.assertEqual(qs[0]["passage"], qs[1]["passage"])
        self.assertEqual(len(qs), 4)

    def test_tf(self):
        q = self.db.get("exam", "KHTN")["items"][0]
        for values in itertools.product([False, True], repeat=4):
            got = grade([q], {"0": {str(i): v for i, v in enumerate(values)}})
            self.assertEqual(
                got[0],
                sum(a == b for a, b in zip(values, [True, False, True, False])) * 0.25,
            )

    def test_rights(self):
        u = self.db.get("user", "hs02")
        e = self.db.get("exam", "KHTN")
        self.assertTrue(verify(u, "Hs@2026!"))
        self.assertFalse(allowed(e, u))
        u["extra"] = ["KHTN"]
        self.assertTrue(allowed(e, u))
        u["active"] = False
        self.assertFalse(allowed(e, u))

    def test_resume(self):
        k = self.db.start("hs01", "KHTN")
        a = self.db.get("attempt", k)
        m = dict(nonce=a["nonce"], seq=1, answers={"1": 1}, tabs=0)
        self.db.save(k, m)
        b = self.db.get("attempt", self.db.start("hs01", "KHTN"))
        self.assertEqual(a["deadline"], b["deadline"])
        self.assertEqual(b["answers"], m["answers"])
        c = self.db.save(k, dict(m, seq=2, submit=True))
        self.assertEqual(score(c), 3.33)
        self.assertEqual(self.db.save(k, dict(m, seq=3, answers={})), c)


if __name__ == "__main__":
    unittest.main()
