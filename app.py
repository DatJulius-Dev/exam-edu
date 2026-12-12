import os, time, html, datetime, copy, zipfile
import streamlit as st
import streamlit.components.v1 as components
from store import Store, verify, password, user, allowed, uid
from exam import (
    ROOT,
    MAU,
    TYPES,
    rich,
    stem,
    rows,
    parse,
    grouped,
    label,
    score,
    export,
)

st.set_page_config(page_title="EduExam • Phòng kiểm tra", page_icon="📖", layout="wide")
st.markdown(
    "<style>" + (ROOT / "style.css").read_text(encoding="utf8") + "</style>",
    unsafe_allow_html=True,
)
room = components.declare_component("exam_room", path=str(ROOT / "room"))
S = st.session_state
esc = html.escape


def env(k):
    try:
        return st.secrets.get(k, os.getenv(k, ""))
    except FileNotFoundError:
        return os.getenv(k, "")


url = env("DATABASE_URL")
demo = not url and not env("ADMIN_PASSWORD")


@st.cache_resource
def connect(url, secret, demo):
    db = Store(url)
    db.init(secret, demo)
    return db


if url and not env("ADMIN_PASSWORD"):
    st.error("Cần cấu hình ADMIN_PASSWORD trong Secrets.")
    st.stop()
db = connect(url, env("ADMIN_PASSWORD") or "Admin@2026!", demo)


def go(msg=""):
    S.notice = msg
    st.rerun()


def hero(title, sub):
    st.markdown(
        f'<div class="hero"><span>EDUEXAM &nbsp; / &nbsp; {esc(config["title"].upper())}</span><b>{esc(title)}</b><p>{esc(sub)}</p></div>',
        unsafe_allow_html=True,
    )


def dl(name, title):
    st.download_button(
        title, (MAU / name).read_bytes(), file_name=name, use_container_width=True
    )


def dt(t):
    return datetime.datetime.fromtimestamp(
        t, datetime.timezone(datetime.timedelta(hours=7))
    ).strftime("%d/%m/%Y %H:%M")


def log(msg):
    db.put("log", uid(), dict(time=time.time(), login=login, msg=msg))


def logout():
    S.clear()
    st.rerun()


config = db.get("config", "school")
roles = dict(admin="Quản trị viên", teacher="Giáo viên", student="Học sinh")
if S.get("notice"):
    st.toast(S.pop("notice"))
if not S.get("login"):
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        hero(
            "Phòng kiểm tra trực tuyến",
            "Soạn đề, giao bài theo lớp và xem kết quả tại một nơi.",
        )
        st.subheader("Học và kiểm tra")
        st.write(
            "Đăng nhập bằng tài khoản được cấp. Bài đang làm sẽ được lưu và có thể tiếp tục trong thời gian quy định."
        )
        if demo:
            st.info("Chế độ thử trên máy • SQLite")
            st.table(
                [
                    {"Vai trò": r, "Tài khoản": a, "Mật khẩu": p}
                    for r, a, p in [
                        ("Quản trị", "admin", "Admin@2026!"),
                        ("Giáo viên", "giaovien", "Gv@2026!"),
                        ("Lớp 10A1", "hs01", "Hs@2026!"),
                        ("Lớp 12A1", "hs02", "Hs@2026!"),
                        ("Lớp 10A2", "hs03", "Hs@2026!"),
                    ]
                ]
            )
    with right, st.form("login_form"):
        st.subheader("Đăng nhập")
        account = st.text_input("Tên đăng nhập").strip().lower()
        pw = st.text_input("Mật khẩu", type="password")
        if st.form_submit_button("Đăng nhập", type="primary", use_container_width=True):
            u = db.get("user", account)
            if verify(u, pw) and u["active"]:
                S.login = account
                S.auth = u["hash"]
                db.put(
                    "log", uid(), dict(time=time.time(), login=account, msg="Đăng nhập")
                )
                go()
            else:
                st.error("Thông tin không khớp hoặc tài khoản đã khóa.")
    with right, st.expander("Học sinh đăng ký bằng mã mời"):
        with st.form("join", clear_on_submit=True):
            invite = st.text_input("Mã lớp do giáo viên cấp").strip()
            name = st.text_input("Họ và tên").strip()
            k = st.text_input("Tài khoản mới").strip().lower()
            p = st.text_input("Mật khẩu mới", type="password")
            if st.form_submit_button("Đăng ký"):
                c = next(
                    (
                        c
                        for c, v in db.all("class").items()
                        if invite and v.get("invite") == invite
                    ),
                    None,
                )
                if (
                    c
                    and k
                    and ":" not in k
                    and name
                    and len(p) >= 8
                    and not db.get("user", k)
                ):
                    if not db.add_user(k, user(name, "student", p, c, k)):
                        st.error("Tài khoản đã tồn tại.")
                        st.stop()
                    st.success("Đã tạo tài khoản. Đăng nhập ở trên.")
                else:
                    st.error(
                        "Kiểm tra mã mời, tài khoản chưa trùng và mật khẩu từ 8 ký tự."
                    )
    st.stop()
login = S.login
me = db.get("user", login)
if not me or not me["active"] or me["hash"] != S.auth:
    logout()
admin = me["role"] == "admin"
staff = me["role"] != "student"
classes = {} if S.get("taking") else db.all("class")
exams = {} if S.get("taking") else db.all("exam")
mine = {
    k: e
    for k, e in exams.items()
    if admin or (staff and e["owner"] == login) or (not staff and allowed(e, me))
}


def preview(q, i):
    passage = "<aside>" + rich(q["passage"]) + "</aside>" if q.get("passage") else ""
    choices = q.get("statements") or q.get("options") or []
    body = "".join(
        "<br>" + ("abcd" if q["type"] == "tf_group" else "ABCD")[j] + ". " + rich(x)
        for j, x in enumerate(choices)
    )
    st.markdown(
        f'<div class="sheet">{passage}<b>Câu {i+1}.</b> {stem(q)} &nbsp; <small>({q["points"]} đ)</small>{body}</div>',
        unsafe_allow_html=True,
    )


def review(a, key):
    st.subheader(a["title"])
    st.write(f"{a['name']} · {a['cls']} · {dt(a['end'])} · Rời trang {a['tabs']} lần")
    st.metric("Điểm quy đổi", f"{score(a):.2f} / 10")
    if any(q["type"] == "essay" for q in a["items"]):
        st.info("Điểm tự luận tính theo từ khóa cho đến khi giáo viên chấm lại.")
    if a.get("note"):
        st.write(a["note"])
    if not staff and not config["review"]:
        return
    marks = list(a["marks"])
    for i, q in enumerate(a["items"]):
        preview(q, i)
        st.write("Bài làm — " + label(q, a["answers"].get(str(i))))
        st.markdown(
            "Đáp án — "
            + rich(
                label(
                    q,
                    q.get(
                        "correctAnswer",
                        q.get("sampleAnswer") or q.get("rubricKeywords", []),
                    ),
                )
            ),
            unsafe_allow_html=True,
        )
        if q.get("explanation"):
            st.markdown(rich(q["explanation"]), unsafe_allow_html=True)
        if staff:
            marks[i] = st.number_input(
                "Điểm câu " + str(i + 1),
                0.0,
                float(q["points"]),
                float(marks[i]),
                step=0.05,
                key=key + str(i),
            )
        else:
            st.caption(f"Đạt {marks[i]} / {q['points']} điểm")
    if staff:
        note = st.text_area("Nhận xét", a.get("note", ""), key="note" + key)
        if st.button("Lưu điểm và nhận xét"):
            with db.tx() as (_, get, put):
                latest = get("attempt", key)
                if latest["nonce"] != a["nonce"]:
                    raise ValueError("Bài đã chuyển vào lịch sử. Mở lại bảng điểm.")
                latest.update(marks=marks, note=note)
                put("attempt", key, latest)
            log("Chấm lại " + key)
            go("Đã lưu điểm")


def attempts():
    data = db.all("attempt", "" if staff else login + ":")
    result = {}
    for k, a in data.items():
        if staff and not admin and a["eid"] not in mine:
            continue
        if not a.get("end") and time.time() >= a["deadline"]:
            a = db.save(k)
        result[k] = a
    return dict(sorted(result.items(), key=lambda x: -x[1]["start"]))


@st.fragment(run_every=12)
def monitor(k, nonce):
    reminder = db.get("reminder", nonce)
    if reminder:
        st.warning("Giáo viên nhắc · " + reminder)
    a = db.get("attempt", k)
    if a and (a.get("end") or time.time() > a["deadline"] + 2):
        st.rerun()


def take(k):
    a = db.get("attempt", k)
    if not a or a["login"] != login or staff:
        logout()
    if not a.get("end") and time.time() >= a["deadline"]:
        a = db.save(k)
    if a.get("end"):
        if st.button("← Về danh sách đề"):
            S.pop("taking")
            go()
        review(a, k)
        return
    st.subheader(a["title"])
    st.caption(
        me["name"]
        + "  /  "
        + me["cls"]
        + "  •  Hạn nộp "
        + dt(a["deadline"])
        + "  •  Đồng hồ vẫn chạy khi đóng trang."
    )
    items = [
        dict(
            type=q["type"],
            points=q["points"],
            content=stem(q),
            groupId=q.get("groupId", ""),
            passage=rich(q.get("passage", "")),
            options=list(map(rich, q.get("options", []))),
            statements=list(map(rich, q.get("statements", []))),
            audio=q.get("audioScript")
            or (a["audio"] if q["type"].startswith("listening") else ""),
        )
        for q in a["items"]
    ]
    monitor(k, a["nonce"])
    msg = room(
        items=items,
        nonce=a["nonce"],
        answers=a["answers"],
        tabs=a["tabs"],
        seq=a["seq"],
        remaining=max(0, a["deadline"] - time.time()),
        key="room" + a["nonce"],
        default=None,
    )
    if msg and msg.get("nonce") == a["nonce"] and msg["seq"] > a["seq"]:
        db.save(k, msg)
        st.rerun()
    if st.button("Thoát phòng và giữ thời gian còn lại"):
        S.pop("taking")
        go()


def lobby():
    hero("Đề được giao", me["name"] + " · Lớp " + me["cls"])
    st.button("↻ Cập nhật đề")
    hist = attempts()
    if not mine:
        st.info("Chưa có đề đang mở cho lớp hoặc tài khoản này.")
    cols = st.columns(2)
    for i, (eid, e) in enumerate(mine.items()):
        with cols[i % 2], st.container(border=True):
            st.caption(
                e["subject"]
                + "   •   "
                + str(e["durationMinutes"])
                + " phút   •   "
                + str(len(e["items"]))
                + " câu"
            )
            st.subheader(e["title"])
            a = hist.get(login + ":" + eid)
            ended = a and a.get("end")
            if ended:
                st.write(f"Lần gần nhất · {score(a):.2f}/10")
            if st.button(
                "Làm lại" if ended else "Tiếp tục làm bài" if a else "Bắt đầu làm bài",
                key=eid,
                disabled=bool(ended and not config["retake"]),
                type="primary",
            ):
                S.taking = db.start(login, eid)
                go()


def roster():
    hero("Danh sách lớp", "Tạo lớp, nhập học sinh từ Excel và quản lý tài khoản.")
    with st.expander("Thêm lớp", expanded=not classes):
        c = st.text_input("Tên lớp").strip().upper()
        teacher = st.text_input("Giáo viên chủ nhiệm")
        if st.button("Tạo lớp"):
            if not c or c in classes:
                raise ValueError("Tên lớp trống hoặc đã tồn tại.")
            db.put("class", c, dict(teacher=teacher))
            go("Đã tạo lớp")
    if classes:
        with st.expander("Thông tin lớp và mã mời học sinh"):
            cls = st.selectbox("Lớp cần quản lý", sorted(classes))
            row = classes[cls]
            teacher = st.text_input(
                "Chủ nhiệm", row.get("teacher", ""), key="teacher" + cls
            )
            if st.button("Lưu chủ nhiệm"):
                row["teacher"] = teacher
                db.put("class", cls, row)
                go()
            if row.get("invite"):
                st.code(row["invite"])
            a, b = st.columns(2)
            if a.button("Tạo mã mời mới"):
                row["invite"] = uid()[:12]
                db.put("class", cls, row)
                go()
            if b.button("Tắt mã mời"):
                row.pop("invite", None)
                db.put("class", cls, row)
                go()
    users = db.all("user")
    col1, col2 = st.columns([1, 2])
    with col1:
        dl("Mau_Danh_sach_lop.xlsx", "↓ Tải mẫu danh sách lớp")
        st.caption(
            "Thay hai dòng ví dụ. Giữ nguyên tiêu đề cột. Mã HS và tài khoản cần duy nhất."
        )
    f = col2.file_uploader(
        "Nhập danh sách học sinh",
        type=["xlsx", "csv"],
        key="roster" + str(S.get("roster_id", 0)),
    )
    if f:
        raw = rows(f.getvalue(), f.name)
        if not raw:
            raise ValueError("Không có học sinh.")
        batch = {}
        codes = {u.get("code") for u in users.values()}
        for i, r in enumerate(raw, 2):

            def val(k):
                return str(r.get(k) or "").strip()

            k = val("TaiKhoan").lower()
            code = val("MaHS")
            if (
                not all([k, code, val("HoVaTen"), val("Lop"), val("MatKhau")])
                or ":" in k
                or k in users
                or k in batch
                or code in codes
            ):
                raise ValueError(
                    f"Dòng {i} thiếu thông tin, trùng tài khoản hoặc mã HS. Chưa nhập dòng nào."
                )
            codes.add(code)
            batch[k] = {x: val(x) for x in r}
        st.dataframe(
            [{k: v for k, v in r.items() if k != "MatKhau"} for r in batch.values()],
            hide_index=True,
        )
        if st.button(f"Xác nhận nhập {len(batch)} học sinh"):
            with db.tx() as (_, get, put):
                for k, r in batch.items():
                    if get("user", k):
                        raise ValueError("Tài khoản vừa được tạo.")
                    c = r["Lop"].upper()
                    if not get("class", c):
                        put("class", c, dict(teacher=r.get("GVCN", "")))
                    u = user(r["HoVaTen"], "student", r["MatKhau"], c, r["MaHS"])
                    u.update(dob=r.get("NgaySinh", ""), gender=r.get("GioiTinh", ""))
                    put("user", k, u)
            log("Nhập " + str(len(batch)) + " học sinh")
            S.roster_id = S.get("roster_id", 0) + 1
            go("Đã nhập danh sách")
    with st.expander("Tạo tài khoản thủ công"):
        with st.form("create"):
            name = st.text_input("Họ tên")
            k = st.text_input("Tài khoản").strip().lower()
            p = st.text_input("Mật khẩu ban đầu", type="password")
            role = st.selectbox(
                "Vai trò",
                ["student", "teacher"] if admin else ["student"],
                format_func=roles.get,
            )
            c = st.selectbox("Lớp học", sorted(classes))
            code = st.text_input("Mã HS")
            if st.form_submit_button("Tạo tài khoản"):
                if (
                    not k
                    or ":" in k
                    or not name
                    or not p
                    or k in users
                    or (role == "student" and not c)
                ):
                    raise ValueError("Kiểm tra tên, mật khẩu, lớp và tài khoản.")
                db.put(
                    "user",
                    k,
                    user(name, role, p, c if role == "student" else "", code or k),
                )
                go("Đã tạo tài khoản")
    flt = st.selectbox("Lọc lớp", ["Tất cả"] + sorted(classes))
    students = {
        k: u
        for k, u in users.items()
        if (u["role"] == "student" or (admin and u["role"] == "teacher"))
        and (flt == "Tất cả" or u["cls"] == flt)
    }
    if not students:
        return
    table = [
        {
            "Mã": u["code"],
            "Họ tên": u["name"],
            "Lớp": u["cls"],
            "Tài khoản": k,
            "Trạng thái": "Mở" if u["active"] else "Khóa",
        }
        for k, u in students.items()
    ]
    st.dataframe(table, hide_index=True)
    st.download_button(
        "Xuất danh sách",
        export([list(table[0])] + [list(r.values()) for r in table]),
        "Danh_sach.xlsx",
    )
    k = st.selectbox(
        "Chọn tài khoản để chỉnh sửa",
        students.keys(),
        format_func=lambda x: students[x]["name"] + " · " + x,
    )
    u = students[k]
    with st.form("edit" + k):
        u["name"] = st.text_input("Họ và tên", u["name"])
        u["active"] = st.checkbox("Được đăng nhập", u["active"])
        if u["role"] == "student":
            u["cls"] = st.selectbox(
                "Lớp", list(classes), index=list(classes).index(u["cls"])
            )
            u["extra"] = [x for x in u["extra"] if x not in mine] + st.multiselect(
                "Giao thêm đề riêng ngoài quyền theo lớp",
                list(mine),
                default=[x for x in u["extra"] if x in mine],
                format_func=lambda x: mine[x]["title"],
            )
        p = st.text_input("Đặt lại mật khẩu nếu cần", type="password")
        if st.form_submit_button("Lưu tài khoản"):
            if p:
                u["hash"] = password(p)
            db.put("user", k, u)
            log("Cập nhật " + k)
            go("Đã lưu")


def editor(items):
    choices = [-1] + list(range(len(items)))
    n = st.selectbox(
        "Chọn câu",
        choices,
        format_func=lambda i: "＋ Thêm câu" if i < 0 else f"Câu {i+1}",
    )
    q = items[n] if n >= 0 else {}
    prefix = str(S.revision) + ":" + str(n)
    t = st.selectbox(
        "Dạng câu",
        list(TYPES),
        list(TYPES).index(q.get("type", "mcq")),
        format_func=TYPES.get,
        key="t" + prefix,
    )
    with st.form("question" + prefix + t):
        st.caption(
            "Dùng <b><u>glad</u></b> để in đậm và gạch chân. H2O, 2^4 và SO_{4}^{2-} được định dạng tự động."
        )
        g = st.text_input("Mã chùm", q.get("groupId", "")).strip()
        p = st.text_area(
            "Ngữ liệu chung (có thể bỏ trống nếu đã có mã)", q.get("passage", "")
        )
        body = st.text_area("Nội dung câu hỏi", q.get("content", ""))
        pts = st.number_input(
            "Điểm tối đa", 0.01, 100.0, float(q.get("points", 1)), step=0.25
        )
        r = dict(LoaiCauHoi=t, Diem=pts, NoiDung=body, NguLieu=p, MaChum=g)
        if t.startswith("listening"):
            r["AudioScript"] = st.text_area("Kịch bản nghe", q.get("audioScript", ""))
        if t in ("mcq", "tf_group"):
            opts = q.get("statements" if t == "tf_group" else "options") or []
            for j, k in enumerate("ABCD"):
                r[k] = st.text_input(k, opts[j] if j < len(opts) else "")
        if t in ("mcq", "listening_tf"):
            keys = "ABCD" if t == "mcq" else "TF"
            r["DapAnDung"] = st.radio(
                "Đáp án",
                list(keys),
                index=q["correctAnswer"] if q.get("type") == t else 0,
                horizontal=True,
            )
        elif t == "tf_group":
            flags = q["correctAnswer"] if q.get("type") == t else [True] * 4
            r["DapAnDung"] = ",".join(
                c.radio(
                    k,
                    ["Đ", "S"],
                    index=int(not flags[i]),
                    horizontal=True,
                    key=prefix + k,
                )
                for i, (k, c) in enumerate(zip("abcd", st.columns(4)))
            )
        elif t == "essay":
            r["TuKhoaTuLuan"] = st.text_input(
                "Từ khóa cách nhau bằng dấu phẩy",
                ", ".join(q.get("rubricKeywords", [])),
            )
            r["BaiGiaiMau"] = st.text_area("Bài mẫu", q.get("sampleAnswer", ""))
        else:
            r["DapAnDung"] = st.text_input(
                "Đáp án chấp nhận, cách nhau bằng |",
                " | ".join(q["correctAnswer"]) if q.get("type") == t else "",
            )
        r["GiaiThich"] = st.text_area("Giải thích", q.get("explanation", ""))
        if st.form_submit_button("Đưa vào bản soạn"):
            if g and not p:
                r["NguLieu"] = next(
                    (x["passage"] for x in items if x.get("groupId") == g), ""
                )
            new = parse(export([list(r), list(r.values())]), "q.xlsx")[0]
            if g:
                for x in items:
                    if x.get("groupId") == g:
                        x["passage"] = new["passage"]
            if n < 0:
                items.append(new)
            else:
                items[n] = new
            S.revision += 1
            go("Đã cập nhật bản soạn. Nhấn Lưu đề để áp dụng.")
    if n >= 0 and st.button("Xóa câu khỏi bản soạn"):
        items.pop(n)
        S.revision += 1
        go()


def bank():
    hero(
        "Ngân hàng đề", "Nhập đề theo mẫu hoặc soạn từng câu. Chọn lớp trước khi mở đề."
    )
    for c, name, title in zip(
        st.columns(3),
        ["Mau_Tieng_Anh.xlsx", "Mau_KHTN.xlsx", "Mau_Chum.txt"],
        ["↓ Tiếng Anh", "↓ KHTN", "↓ Câu chùm"],
    ):
        with c:
            dl(name, title)
    eid = st.selectbox(
        "Quản lý đề",
        [""] + list(mine),
        format_func=lambda x: mine[x]["title"] if x else "＋ Tạo đề mới",
    )
    if S.get("editing") != eid:
        S.editing = eid
        S.revision = S.get("revision", 0) + 1
        S.draft = copy.deepcopy(mine[eid]["items"]) if eid else []
    e = mine.get(eid, {})
    title = st.text_input("Tên đề", e.get("title", ""), key="title" + eid)
    a, b = st.columns(2)
    subj = a.text_input("Môn học", e.get("subject", ""), key="subject" + eid)
    mins = b.number_input(
        "Thời gian (phút)", 1, 240, int(e.get("durationMinutes", 15)), key="mins" + eid
    )
    targets = st.multiselect(
        "Giao cho lớp",
        sorted(classes),
        [x for x in e.get("classes", []) if x in classes],
        key="classes" + eid,
    )
    opened = st.checkbox(
        "Mở đề cho học sinh được giao", e.get("open", False), key="open" + eid
    )
    items = S.draft
    with st.expander("Nhập từ Excel, CSV, Word hoặc TXT", expanded=not items):
        st.caption(
            "Word dùng bố cục như mẫu TXT, mỗi phương án một dòng và có dòng Đáp án. Excel giữ nguyên tên cột. Dùng cùng MaChum cho các câu có chung ngữ liệu."
        )
        f = st.file_uploader(
            "Chọn tệp đề",
            type=["xlsx", "csv", "txt", "docx"],
            key="upload" + eid + str(S.revision),
        )
        if f:
            new = parse(f.getvalue(), f.name)
            st.write(f"Đọc được {len(new)} câu")
            for i, q in enumerate(new):
                preview(q, i)
            if st.button("Thêm các câu vào bản soạn"):
                S.draft = grouped(items + new)
                S.revision += 1
                go("Đã thêm câu")
    with st.expander("Soạn hoặc sửa từng câu"):
        editor(items)
    st.subheader(
        f"Bản soạn · {len(items)} câu · {sum(q['points'] for q in items):g} điểm"
    )
    st.caption(
        "Lưu trước khi chuyển sang đề khác. Bài đã bắt đầu giữ phiên bản tại thời điểm vào thi."
    )
    if st.button("Lưu đề", type="primary"):
        if not title.strip() or not subj.strip() or not items:
            raise ValueError("Cần nhập tên đề, môn học và ít nhất một câu.")
        k = eid or uid()
        e.update(
            id=k,
            title=title,
            subject=subj,
            classes=targets,
            durationMinutes=mins,
            owner=e.get("owner", login),
            items=grouped(items),
            open=opened,
        )
        db.put("exam", k, e)
        log("Lưu đề " + title)
        S.pop("editing")
        go("Đã lưu đề " + title)
    for i, q in enumerate(items):
        preview(q, i)
        st.caption(
            "Đáp án · " + label(q, q.get("correctAnswer", q.get("rubricKeywords", [])))
        )
    if eid and st.checkbox("Tôi muốn xóa đề này") and st.button("Xác nhận xóa đề"):
        db.put("exam", eid, None)
        S.pop("editing")
        log("Xóa " + title)
        go()


def results():
    hero(
        "Bảng điểm" if staff else "Kết quả của tôi",
        "Điểm được quy đổi về thang 10. Chọn bài để xem chi tiết.",
    )
    data = attempts()
    st.button("Cập nhật kết quả")
    if staff:
        live = [
            {
                "Học sinh": a["name"],
                "Lớp": a["cls"],
                "Đề": a["title"],
                "Hạn nộp": dt(a["deadline"]),
                "Rời trang": a["tabs"],
            }
            for a in data.values()
            if not a.get("end")
        ]
        if live:
            st.write("Đang làm bài")
            st.dataframe(live, hide_index=True)
            active = [k for k, a in data.items() if not a.get("end")]
            choice = st.selectbox(
                "Gửi nhắc nhở",
                active,
                format_func=lambda k: data[k]["name"] + " · " + data[k]["title"],
            )
            reminder = st.text_input("Lời nhắc")
            if st.button("Gửi đến phòng thi") and reminder:
                db.put("reminder", data[choice]["nonce"], reminder)
                go("Đã gửi")
    data = {k: a for k, a in data.items() if a.get("end")}
    if not data:
        st.info("Chưa có bài nộp.")
        return
    if staff:
        f, g = st.columns(2)
        c = f.selectbox("Lớp", ["Tất cả"] + sorted({a["cls"] for a in data.values()}))
        t = g.selectbox("Đề", ["Tất cả"] + sorted({a["title"] for a in data.values()}))
        data = {
            k: a
            for k, a in data.items()
            if c in ("Tất cả", a["cls"]) and t in ("Tất cả", a["title"])
        }
        if not data:
            st.info("Chưa có bài phù hợp.")
            return
        marks = [score(a) for a in data.values()]
        for col, n, v in zip(
            st.columns(3),
            ["Bài nộp", "Trung bình", "Cao nhất"],
            [len(data), round(sum(marks) / len(marks), 2), max(marks)],
        ):
            col.metric(n, v)
        st.bar_chart(
            {
                "Mốc điểm": list(range(11)),
                "Số bài": [sum(int(m) == i for m in marks) for i in range(11)],
            },
            x="Mốc điểm",
            y="Số bài",
            height=180,
        )
    table = [
        {
            "Học sinh": a["name"],
            "Tài khoản": a["login"],
            "Lớp": a["cls"],
            "Đề": a["title"],
            "Điểm": score(a),
            "Nộp lúc": dt(a["end"]),
            "Rời trang": a["tabs"],
        }
        for a in data.values()
    ]
    st.dataframe(table, hide_index=True)
    if staff:
        st.download_button(
            "Xuất bảng điểm Excel",
            export([list(table[0])] + [list(r.values()) for r in table]),
            "Bang_diem.xlsx",
        )
    k = st.selectbox(
        "Chi tiết bài làm",
        list(data),
        format_func=lambda x: data[x]["name"]
        + " · "
        + data[x]["title"]
        + " · "
        + dt(data[x]["end"])
        + " · "
        + data[x]["nonce"][:4],
    )
    review(data[k], k)


def study():
    hero("Góc ôn tập", "Xem ghi chú của lớp và ôn lại các câu đã làm.")
    if staff:
        with st.expander("Đăng ghi chú"):
            with st.form("newnote", clear_on_submit=True):
                c = st.multiselect("Gửi đến lớp", list(classes))
                title = st.text_input("Tiêu đề")
                body = st.text_area("Nội dung ghi chú")
                if st.form_submit_button("Đăng"):
                    if not c or not title or not body:
                        raise ValueError("Chọn lớp và nhập đủ nội dung.")
                    db.put(
                        "note",
                        uid(),
                        dict(
                            classes=c,
                            title=title,
                            body=body,
                            author=login,
                            time=time.time(),
                        ),
                    )
                    go()
    for k, n in sorted(db.all("note").items(), key=lambda x: -x[1]["time"]):
        if staff or me["cls"] in n["classes"]:
            with st.container(border=True):
                st.subheader(n["title"])
                st.caption(
                    n["author"]
                    + " · "
                    + ", ".join(n["classes"])
                    + " · "
                    + dt(n["time"])
                )
                st.markdown(rich(n["body"]), unsafe_allow_html=True)
                if (admin or login == n["author"]) and st.button("Gỡ ghi chú", key=k):
                    db.put("note", k, None)
                    go()
    if staff or not config["review"]:
        return
    st.subheader("Thẻ ôn tập")
    missed = st.toggle("Chỉ xem câu chưa đạt trọn điểm", True)
    deck = []
    for a in attempts().values():
        if not a.get("end"):
            continue
        for i, q in enumerate(a["items"]):
            if not missed or a["marks"][i] < q["points"]:
                deck.append(q)
    if not deck:
        st.caption("Chưa có thẻ trong mục này.")
        return
    idx = st.number_input("Thẻ số", 1, len(deck), 1) - 1
    q = deck[idx]
    preview(q, idx)
    with st.expander("Lật thẻ xem đáp án"):
        st.write(
            label(
                q,
                q.get(
                    "correctAnswer",
                    q.get("sampleAnswer") or q.get("rubricKeywords", []),
                ),
            )
        )
        st.markdown(rich(q.get("explanation", "")), unsafe_allow_html=True)


def settings():
    st.subheader("Cài đặt hệ thống")
    with st.form("settings"):
        config["title"] = st.text_input("Tên trường", config["title"])
        config["retake"] = st.checkbox("Cho phép thi lại", config["retake"])
        config["review"] = st.checkbox("Cho xem đáp án sau khi nộp", config["review"])
        if st.form_submit_button("Lưu cài đặt"):
            db.put("config", "school", config)
            go()
    st.subheader("Nhật ký")
    st.dataframe(
        [
            dict(Lúc=dt(x["time"]), Người=x["login"], Việc=x["msg"])
            for x in sorted(db.all("log").values(), key=lambda x: -x["time"])
        ][:200]
    )


def profile():
    st.subheader("Tài khoản của tôi")
    st.write(me["name"] + " · " + login)
    with st.form("password"):
        old = st.text_input("Mật khẩu hiện tại", type="password")
        new = st.text_input("Mật khẩu mới", type="password")
        if st.form_submit_button("Đổi mật khẩu"):
            if not verify(me, old) or len(new) < 8:
                raise ValueError(
                    "Kiểm tra mật khẩu cũ và nhập mật khẩu mới từ 8 ký tự."
                )
            me["hash"] = password(new)
            db.put("user", login, me)
            logout()


try:
    if S.get("taking"):
        take(S.taking)
    else:
        pages = (
            {"Danh sách lớp": roster, "Ngân hàng đề": bank, "Bảng điểm": results}
            if staff
            else {"Phòng thi": lobby, "Kết quả": results}
        )
        if admin:
            pages["Cài đặt"] = settings
        pages["Góc ôn tập"] = study
        pages["Tài khoản"] = profile
        with st.sidebar:
            st.title("EduExam")
            st.write(me["name"])
            st.caption(roles[me["role"]] + " · " + ("PostgreSQL" if url else "SQLite"))
            page = st.radio("Điều hướng", list(pages), label_visibility="collapsed")
            if st.button("Đăng xuất"):
                logout()
        pages[page]()
except (ValueError, KeyError, IndexError, StopIteration, zipfile.BadZipFile) as ex:
    st.error("Vui lòng kiểm tra dữ liệu. " + str(ex))
