"""Parse WordprocessingML by visible lines, preserving inline formatting across splits."""

import re
from io import BytesIO
from zipfile import ZipFile
from lxml import etree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
Q = re.compile(r"^(?:question|câu(?: hỏi)?)\s*(\d{1,3})\s*[.:)–-]\s*", re.I)
OPT = re.compile(r"(?<!\S)([A-D])[.)：:]\s*")
TITLE = re.compile(r"(?:\bTEST\s*\d+|Mã\s*(?:đề\s*)?\d+|ĐỀ SỐ\s*\d+)\b", re.I)
SECTION = re.compile(
    r"^(?:Read (?:the |each )|Mark the letter|Choose (?:the |an )|Synonym\b|Antonym\b|Đọc (?:đoạn|văn)|Dựa vào |Chọn phương án)",
    re.I,
)
END = re.compile(
    r"^[-_ –.]*?(?:HẾT|THE END|BẢNG TỪ VỰNG|BẢNG CẤU TRÚC|PHIẾU TRẢ LỜI|HƯỚNG DẪN GIẢI)\b",
    re.I,
)
KEY = re.compile(r"^(?:ĐÁP ÁN|ANSWER KEY)\b", re.I)


def lines(data):
    with ZipFile(BytesIO(data)) as z:
        info = z.getinfo("word/document.xml")
        if info.file_size > 20_000_000:
            raise ValueError("Tài liệu quá dài, vui lòng chia nhỏ tệp.")
        root = ET.fromstring(
            z.read(info), parser=ET.XMLParser(resolve_entities=False, no_network=True)
        )
    for p in root.iter(W + "p"):
        if any(a.tag in (W + "txbxContent", W + "del") for a in p.iterancestors()):
            continue
        chars = []
        styles = []
        for r in p.iter(W + "r"):
            if any(a.tag in (W + "txbxContent", W + "del") for a in r.iterancestors()):
                continue
            props = r.find(W + "rPr")
            tags = []
            if props is not None:
                for tag, out in [("b", "b"), ("u", "u"), ("i", "i")]:
                    v = props.find(W + tag)
                    if v is not None and v.get(W + "val") not in (
                        "none",
                        "0",
                        "false",
                        "off",
                    ):
                        tags.append(out)
                vert = props.find(W + "vertAlign")
                if vert is not None and vert.get(W + "val") in (
                    "superscript",
                    "subscript",
                ):
                    tags.append(
                        "sup" if vert.get(W + "val") == "superscript" else "sub"
                    )
            for t in r:
                if t.tag in (W + "br", W + "cr"):
                    if chars:
                        yield "".join(chars).rstrip(), styles
                    chars = []
                    styles = []
                    continue
                if t.tag not in (W + "t", W + "tab"):
                    continue
                for c in t.text or " ":
                    if c in "\u200b\u00ad\ufeff":
                        continue
                    if c.isspace():
                        if not chars or chars[-1] == " ":
                            continue
                        c = " "
                    chars.append(c)
                    styles.append(tags)
        if chars:
            yield "".join(chars).rstrip(), styles


def rich(s, styles, start=0, end=None, stem=False):
    out = []
    old = []
    for c, t in zip(s[start:end], styles[start:end]):
        if t != old:
            out.extend("</" + v + ">" for v in reversed(old))
            out.extend("<" + v + ">" for v in t)
            old = t
        out.append(c)
    out.extend("</" + v + ">" for v in reversed(old))
    result = "".join(out).strip()
    if stem and re.fullmatch(r"<b>[^<>]*</b>", result):
        return result[3:-4]
    return result


def parse_word(data):
    return parse_lines(lines(data))


def parse_lines(records):
    docs = []
    header = ""
    context = []
    cur = None
    doc = None
    pending = []
    skip = False
    keymode = False
    keynum = None
    for s, styles in records:
        if not s:
            continue
        q = Q.match(s)
        title = TITLE.search(s) if not q and len(s) < 120 else None
        if (
            title
            and (not cur or skip or len(cur["options"]) == 4)
            and not SECTION.match(s)
        ):
            header = title.group().upper()
            cur = None
            doc = None
            context = []
            pending = []
            skip = keymode = False
            continue
        inline = re.fullmatch(r"(?:Đáp án|Answer)\s*:\s*([A-D])\.?", s, re.I)
        if inline and cur and len(cur["options"]) == 4:
            cur["correctAnswer"] = "ABCD".index(inline[1].upper())
            continue
        if END.match(s) or KEY.match(s):
            skip = True
            cur = None
            context = []
            pending = []
            keymode = bool(KEY.match(s))
            keynum = None
            if not keymode:
                continue
        if keymode and doc and not q:
            if s.isdigit():
                keynum = int(s)
                continue
            if keynum and re.fullmatch("[ABCD]", s):
                doc["keys"][keynum] = "ABCD".index(s)
            keynum = None
            for num, ans in re.findall(r"(?<!\d)(\d{1,3})[.\s:)-]+([A-D])\b", s):
                doc["keys"][int(num)] = "ABCD".index(ans)
            continue
        if SECTION.match(s):
            context = [rich(s, styles)]
            pending = []
            cur = None
            skip = keymode = False
            continue
        if q:
            n = int(q[1])
            if skip and n != 1:
                continue
            if doc is None or skip or (n == 1 and doc["items"]):
                if cur:
                    context = []
                doc = dict(
                    label=header or "Đề " + str(len(docs) + 1),
                    items=[],
                    keys={},
                    warnings=[],
                )
                docs.append(doc)
                header = ""
                skip = keymode = False
            if pending:
                context = pending
                pending = []
            if cur and context:
                span = re.search(
                    r"(?:from|từ)\s*\d+\s*(?:to|đến|[-–])\s*(\d+)",
                    re.sub(r"<[^>]+>", "", context[0]),
                    re.I,
                )
                if span and n > int(span[1]):
                    context = []
            if (
                re.match(r"^[a-e][.)] ", s[q.end() :])
                and context
                and "choose the best answer" in context[0].lower()
            ):
                context = []
            passage = "\n".join(context)
            if n != len(doc["items"]) + 1:
                doc["warnings"].append(f"Kiểm tra thứ tự ở câu {n}.")
            cur = dict(
                sourceNo=n,
                type="mcq",
                content="",
                options=[],
                correctAnswer=None,
                explanation="",
                passage=passage,
                groupId="",
                points=0.25,
            )
            doc["items"].append(cur)
            s = s[q.end() :]
            styles = styles[q.end() :]
        elif skip:
            continue
        elif not cur:
            if context:
                context.append(rich(s, styles))
            continue
        if not s:
            continue
        if len(cur["options"]) == 4 and not q:
            if pending or s.isupper() or re.search(r"\(\d+\)\s*_{2,}", s):
                pending.append(rich(s, styles))
            else:
                cur["options"][3] += " " + rich(s, styles)
            continue
        pos = 0

        def add(a, b):
            if not s[a:b].strip():
                return
            while s[a] == " ":
                a += 1
            while s[b - 1] == " ":
                b -= 1
            if cur["options"]:
                cur["options"][-1] = (
                    cur["options"][-1] + " " + rich(s, styles, a, b)
                ).strip()
            else:
                cur["content"] = (
                    cur["content"] + "\n" + rich(s, styles, a, b, True)
                ).strip()

        for m in OPT.finditer(s):
            if len(cur["options"]) >= 4 or m[1] != "ABCD"[len(cur["options"])]:
                continue
            add(pos, m.start())
            cur["options"].append("")
            pos = m.end()
        add(pos, len(s))
    for doc in docs:
        items = doc["items"]
        keys = doc.pop("keys")
        groups = {}
        for row in items:
            n = row["sourceNo"]
            opts = row["options"]
            ctx = row["passage"]
            if "choose the best answer" in ctx.lower() and re.match(
                r"^[a-e][.)] ", re.sub(r"<[^>]+>", "", row["content"])
            ):
                ctx = row["passage"] = ""
            if len(opts) != 4 or not all(opts):
                doc["warnings"].append(f"Câu {n} chưa tách đủ 4 phương án.")
            if ctx:
                row["groupId"] = groups.setdefault(ctx, "G" + str(n))
            if not row["content"]:
                row["content"] = f"Chọn phương án cho chỗ trống ({n})."
            if re.search("CLOSEST|OPPOSITE|synonym|antonym", ctx, re.I):
                row["content"] = re.sub(
                    r"(?<!<b>)<u>(.*?)</u>", r"<b><u>\1</u></b>", row["content"]
                )
            if (
                re.match(r"^[a-e][.)] ", re.sub(r"<[^>]+>", "", row["content"]))
                and not ctx
            ):
                row["content"] = (
                    "Sắp xếp các câu theo thứ tự phù hợp.\n" + row["content"]
                )
            if n in keys:
                row["correctAnswer"] = keys[n]

    return docs


def upload_word(encoded):
    import base64

    if not isinstance(encoded, str) or len(encoded) > 24000000:
        raise ValueError("Tệp Word quá lớn. Vui lòng chia nhỏ tài liệu.")
    try:
        data = base64.b64decode(encoded, validate=True)
        # Keep the specialised listening, grouped true/false and short-answer parsers.
        records = list(lines(data))
        text = "\n".join(s for s, _ in records)
        if re.search(
            r"^(?:Chùm|Ngữ liệu|Điểm)\s*:|^a\)\s|Listen and (?:decide|fill in)",
            text,
            re.I | re.M,
        ) and not re.search(r"^Question\s+1\b", text, re.M):
            return []
        if not re.search(r"(?<!\S)A[.):]", text):
            return []
        return parse_lines(records)
    except Exception as e:
        raise ValueError(
            "Không đọc được cấu trúc Word. Hãy lưu lại tệp .docx có văn bản và thử lại."
        ) from e
