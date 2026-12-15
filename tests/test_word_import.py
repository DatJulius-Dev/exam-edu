from io import BytesIO
import base64
import unittest
from docx import Document
from word_import import upload_word


def read(doc):
    buf = BytesIO()
    doc.save(buf)
    return upload_word(base64.b64encode(buf.getvalue()).decode())


class WordImport(unittest.TestCase):
    def test_versions(self):
        doc = Document()
        doc.add_paragraph("TEST 3")
        doc.add_paragraph("Choose the option that has CLOSEST meaning.")
        p = doc.add_paragraph("Câu 1: They ")
        p.add_run("agree").underline = True
        p.add_run(".")
        doc.add_paragraph("A. one\tB. two\tC. three\tD. four")
        doc.add_paragraph("---------- HẾT ----------")
        doc.add_paragraph("Câu 2. Mẫu phiếu trả lời")
        doc.add_paragraph("TEST 5")
        doc.add_paragraph("Question 1. a. Hello!\nb. Hi!")
        doc.add_paragraph("A. a-b  B. b-a  C. a-c  D. c-a")
        doc.add_paragraph("BẢNG TỪ VỰNG")
        doc.add_paragraph("extraneous")
        a, b = read(doc)
        self.assertEqual([a["label"], b["label"]], ["TEST 3", "TEST 5"])
        self.assertEqual(len(a["items"]), 1)
        self.assertIn("<b><u>agree</u></b>", a["items"][0]["content"])
        self.assertIn("b. Hi!", b["items"][0]["content"])
        self.assertEqual(b["items"][0]["options"][-1], "c-a")
        self.assertIsNone(a["items"][0]["correctAnswer"])

    def test_table_and_break(self):
        doc = Document()
        doc.add_paragraph("Read the passage from 1 to 2.")
        doc.add_paragraph("Text (1) ___ and (2) ___.\nQuestion 1. A. a B. b")
        doc.add_paragraph("C. c D. d")
        doc.add_paragraph("Question 2.")
        table = doc.add_table(rows=1, cols=4)
        for i, c in enumerate("ABCD"):
            table.cell(0, i).text = c + ". " + str(i)
        doc.add_paragraph("THE END")
        doc.add_paragraph("ĐÁP ÁN")
        doc.add_paragraph("1")
        doc.add_paragraph("B")
        a, b = read(doc)[0]["items"]
        self.assertEqual(a["passage"], b["passage"])
        self.assertIn("(1)", a["passage"])
        self.assertEqual(b["options"], list("0123"))
        self.assertEqual(a["correctAnswer"], 1)
        self.assertIsNone(b["correctAnswer"])

    def test_warn_without_padding(self):
        doc = Document()
        doc.add_paragraph("Question 1: Test A. a B. b D. d")
        d = read(doc)[0]
        self.assertTrue(d["warnings"])
        self.assertLess(len(d["items"][0]["options"]), 4)

    def test_inline_answer(self):
        doc = Document()
        doc.add_paragraph("Câu 1: A. a B. b C. c D. d")
        doc.add_paragraph("Đáp án: C")
        doc.add_paragraph("Câu 2: A. a B. b C. c D. d")
        doc.add_paragraph("Đáp án: D")
        self.assertEqual([q["correctAnswer"] for q in read(doc)[0]["items"]], [2, 3])
