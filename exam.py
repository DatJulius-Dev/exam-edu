import csv, io, re, html, math, unicodedata
from pathlib import Path
from openpyxl import load_workbook, Workbook
from docx import Document

ROOT = Path(__file__).resolve().parent
MAU = ROOT / "mau"
TYPES = {
    "mcq": "Trắc nghiệm",
    "tf_group": "Đúng / Sai",
    "short_answer": "Trả lời ngắn",
    "essay": "Tự luận",
    "listening_tf": "Nghe Đúng / Sai",
    "listening_fill": "Nghe điền từ",
}


def rich(value):
    s = html.escape(str(value))
    s = re.sub(r"&lt;(/?)(b|strong|i|u|em|sub|sup)&gt;", r"<\1\2>", s, flags=re.I)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"_\{([^{}<>]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^(?:\{([^{}<>]+)\}|(-?\d+))", r"<sup>\1\2</sup>", s)

    def formula(m):
        f = m[0]
        if not re.search(r"\d", f) or not re.search(
            r"[A-Z].*[A-Z]|^(H|O|N|F|Cl|Br|I)\d+$", f
        ):
            return f
        return re.sub(r"\d+", r"<sub>\g<0></sub>", f)

    return re.sub(
        r"(?<![A-Za-z])(?:(?:[A-Z][a-z]?|[()])\d*)+(?![A-Za-z])", formula, s
    ).replace("\n", "<br>")


def stem(q):
    return rich(
        re.sub(r"^\s*(?:Question|Câu)\s*\d+\s*[.:)]?\s*", "", q["content"], flags=re.I)
    )


def rows(data, name):
    if name.lower().endswith(".csv"):
        return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    it = book.active.values
    header = [str(x).strip() for x in next(it)]
    return [dict(zip(header, row)) for row in it if any(x is not None for x in row)]


def word(data):
    doc = Document(io.BytesIO(data))

    def convert(run):
        t = run.text
        for enabled, tag in [
            (run.bold, "b"),
            (run.underline, "u"),
            (run.italic, "i"),
            (run.font.subscript, "sub"),
            (run.font.superscript, "sup"),
        ]:
            if enabled:
                t = f"<{tag}>{t}</{tag}>"
        return t

    return "\n".join("".join(map(convert, p.runs)) for p in doc.paragraphs)


def text_rows(text):
    out = []
    group = passage = ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(
            r"<(?:b|u)>((?:Question|Câu)\s*\d+[.:)]|[a-dA-D][.)])\s*</(?:b|u)>",
            r"\1 ",
            line,
        )
        key, _, val = line.partition(":")
        val = val.strip()
        m = re.match(r"(?:Question|Câu)\s*\d+[.:)]\s*(.*)", line, re.I)
        if key.lower() == "chùm":
            group = val
            passage = ""
        elif key.lower() == "ngữ liệu":
            passage = val
        elif m:
            out.append(
                dict(LoaiCauHoi="mcq", MaChum=group, NguLieu=passage, NoiDung=m[1])
            )
        elif not out:
            continue
        elif key.lower() in ("answer", "đáp án"):
            out[-1]["DapAnDung"] = re.sub("<[^>]+>", "", val)
        elif key.lower() == "điểm":
            out[-1]["Diem"] = val
        elif re.match("[a-dA-D][.)]", line):
            if line[0].islower():
                out[-1]["LoaiCauHoi"] = "tf_group"
            out[-1][line[0].upper()] = line[2:].strip()
        else:
            out[-1]["NoiDung"] += "\n" + line
    return out


def parse(data, name):
    ext = name.lower().split(".")[-1]
    raw = (
        text_rows(word(data) if ext == "docx" else data.decode("utf-8-sig"))
        if ext in ("docx", "txt")
        else rows(data, name)
    )
    if not raw:
        raise ValueError("Tệp trống hoặc không đúng mẫu.")
    items = []
    for i, r in enumerate(raw, 2):

        def get(k):
            v = r.get(k)
            return "" if v is None else str(v).strip()

        t = get("LoaiCauHoi").lower() or "mcq"
        t = {
            "rewrite": "short_answer",
            "dungsai": "tf_group",
            "ngan": "short_answer",
            "tuluan": "essay",
        }.get(t, t)
        ans = get("DapAnDung")
        choices = [get("PhuongAn" + k) or get(k) for k in "ABCD"]
        q = dict(
            type=t,
            points=float((get("Diem") or "1").replace(",", ".")),
            content=get("NoiDung"),
            passage=get("NguLieu"),
            groupId=get("MaChum"),
            explanation=get("GiaiThich"),
            audioScript=get("AudioScript"),
        )
        err = ValueError(
            f"Dòng {i} thiếu nội dung hoặc sai loại câu, điểm, đáp án, phương án hay lời đọc."
        )
        if not q["content"] or t not in TYPES or not 0 < q["points"] <= 100:
            raise err
        if t in ("mcq", "tf_group") and not all(choices):
            raise err
        if t.startswith("listening") and not q["audioScript"]:
            raise err
        if t == "mcq":
            if ans.upper() not in list("ABCD"):
                raise err
            q.update(options=choices, correctAnswer="ABCD".index(ans.upper()))
        elif t == "tf_group":
            tokens = re.split("[,;| /]+", ans.lower())
            yes = ["đ", "đúng", "d", "t", "true", "1"]
            no = ["s", "sai", "f", "false", "0"]
            if len(tokens) != 4 or any(x not in yes + no for x in tokens):
                raise err
            q.update(statements=choices, correctAnswer=[x in yes for x in tokens])
        elif t == "listening_tf":
            if ans.upper() not in ["T", "F", "TRUE", "FALSE", "Đ", "S"]:
                raise err
            q.update(
                options=["True", "False"],
                correctAnswer=int(ans.upper() in ["F", "FALSE", "S"]),
            )
        elif t == "essay":
            q.update(
                rubricKeywords=[
                    x.strip()
                    for x in (get("TuKhoaTuLuan") or ans).split(",")
                    if x.strip()
                ],
                sampleAnswer=get("BaiGiaiMau"),
            )
        else:
            q["correctAnswer"] = [a.strip() for a in ans.split("|") if a.strip()]
            if not q["correctAnswer"]:
                raise err
        items.append(q)
    return grouped(items)


def grouped(items):
    groups = {}
    for q in items:
        k = q.get("groupId")
        if (
            k
            and q.get("passage")
            and groups.setdefault(k, q["passage"]) != q["passage"]
        ):
            raise ValueError("Ngữ liệu khác nhau cùng mã " + k)
    for q in items:
        if q.get("groupId"):
            if q["groupId"] not in groups:
                raise ValueError("Thiếu ngữ liệu " + q["groupId"])
            q["passage"] = groups[q["groupId"]]
    return items


def norm(a):
    return " ".join(
        unicodedata.normalize("NFKC", str(a)).casefold().strip().rstrip(".!?").split()
    ).replace(",", ".")


def grade(items, answers):
    result = []
    for i, q in enumerate(items):
        a = answers.get(str(i))
        key = q.get("correctAnswer")
        t = q["type"]
        if t == "tf_group":
            ratio = (
                sum(a.get(str(j)) is v for j, v in enumerate(key)) / 4
                if isinstance(a, dict)
                else 0
            )
        elif t == "essay":
            words = q.get("rubricKeywords", [])
            ratio = sum(norm(x) in norm(a or "") for x in words) / max(len(words), 1)
        elif t in ("mcq", "listening_tf"):
            ratio = int(type(a) == int and a == key)
        else:
            ratio = int(bool(a) and norm(a) in [norm(x) for x in key])
        result.append(round(q["points"] * ratio, 5))
    return result


def score(at):
    return round(10 * sum(at["marks"]) / sum(q["points"] for q in at["items"]), 2)


def label(q, a):
    if a is None:
        return "Chưa trả lời"
    if q["type"] == "tf_group":
        return " · ".join(
            "abcd"[j]
            + ") "
            + {True: "Đ", False: "S", None: "–"}[
                a[j] if isinstance(a, list) else a.get(str(j))
            ]
            for j in range(4)
        )
    if q["type"] in ("mcq", "listening_tf"):
        return ("ABCD" if q["type"] == "mcq" else "TF")[a]
    return " | ".join(a) if isinstance(a, list) else str(a)


def export(rows):
    w = Workbook()
    sheet = w.active
    for row in rows:
        sheet.append(row)
        for cell in sheet[sheet.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = "s"
    for c in sheet[1]:
        sheet.column_dimensions[c.column_letter].width = 24
    buf = io.BytesIO()
    w.save(buf)
    return buf.getvalue()
