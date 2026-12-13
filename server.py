import os, sqlite3, secrets, hashlib, time
from fastapi import FastAPI, HTTPException, Header, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

DB, UP = "fetoholo.db", "uploads"
EXTS, MAXMB = {".glb", ".stl", ".obj"}, 30
os.makedirs(UP, exist_ok=True)

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

with db() as c:
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT, pw BLOB, salt BLOB, is_admin INT DEFAULT 0);
    CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INT, created REAL);
    CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY, user_id INT, title TEXT, week INT, note TEXT, model TEXT, ext TEXT, created REAL);
    """)

def hp(pw, salt): return hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1)

class Reg(BaseModel):
    email: str; password: str; name: str = ""
class Login(BaseModel):
    email: str; password: str; name: str = ""

def me(authorization):
    if not authorization or not authorization.startswith("Bearer "): raise HTTPException(401, "Cần đăng nhập")
    with db() as c:
        u = c.execute("SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.created>?",
                      (authorization[7:], time.time() - 30 * 86400)).fetchone()
    if not u: raise HTTPException(401, "Phiên đăng nhập hết hạn")
    return u

def session(c, uid):
    t = secrets.token_urlsafe(32); c.execute("INSERT INTO sessions VALUES(?,?,?)", (t, uid, time.time())); return t

app = FastAPI(title="FetoHolo API")

@app.post("/api/register")
def register(r: Reg):
    email = r.email.strip().lower()
    if "@" not in email or len(r.password) < 6: raise HTTPException(400, "Email không hợp lệ hoặc mật khẩu dưới 6 ký tự")
    salt = os.urandom(16)
    with db() as c:
        first = c.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
        try:
            cur = c.execute("INSERT INTO users(email,name,pw,salt,is_admin) VALUES(?,?,?,?,?)",
                            (email, r.name.strip()[:80] or email.split("@")[0], hp(r.password, salt), salt, int(first)))
        except sqlite3.IntegrityError: raise HTTPException(400, "Email đã đăng ký")
        name = c.execute("SELECT name FROM users WHERE id=?", (cur.lastrowid,)).fetchone()[0]
        return {"token": session(c, cur.lastrowid), "name": name}

@app.post("/api/login")
def login(r: Login):
    with db() as c:
        u = c.execute("SELECT * FROM users WHERE email=?", (r.email.strip().lower(),)).fetchone()
        if not u or not secrets.compare_digest(u["pw"], hp(r.password, u["salt"])): raise HTTPException(400, "Sai email hoặc mật khẩu")
        return {"token": session(c, u["id"]), "name": u["name"]}

@app.get("/api/cases")
def list_cases():
    with db() as c:
        rows = c.execute("SELECT c.*, u.name author FROM cases c JOIN users u ON u.id=c.user_id ORDER BY c.id DESC LIMIT 200").fetchall()
    return [{"id": r["id"], "title": r["title"], "week": r["week"], "note": r["note"], "author": r["author"],
             "created": r["created"], "has_model": bool(r["model"]), "ext": r["ext"]} for r in rows]

@app.post("/api/cases")
async def create_case(title: str = Form(...), week: int = Form(...), note: str = Form(""),
                      model: UploadFile = File(None), authorization: str = Header(None)):
    u = me(authorization)
    if not 8 <= week <= 40 or not title.strip(): raise HTTPException(400, "Thiếu tiêu đề hoặc tuần thai ngoài 8–40")
    fn = ext = None
    if model and model.filename:
        ext = os.path.splitext(model.filename)[1].lower()
        if ext not in EXTS: raise HTTPException(400, "Chỉ nhận .glb .stl .obj")
        data = await model.read()
        if len(data) > MAXMB * 2**20: raise HTTPException(400, f"File quá {MAXMB}MB")
        fn = secrets.token_hex(12) + ext
        open(os.path.join(UP, fn), "wb").write(data)
    with db() as c:
        cur = c.execute("INSERT INTO cases(user_id,title,week,note,model,ext,created) VALUES(?,?,?,?,?,?,?)",
                        (u["id"], title.strip()[:200], week, note.strip()[:5000], fn, ext, time.time()))
    return {"id": cur.lastrowid}

@app.get("/api/cases/{cid}/model")
def get_model(cid: int):
    with db() as c: r = c.execute("SELECT model FROM cases WHERE id=?", (cid,)).fetchone()
    if not r or not r["model"]: raise HTTPException(404, "Không có mô hình")
    return FileResponse(os.path.join(UP, r["model"]))

@app.delete("/api/cases/{cid}")
def delete_case(cid: int, authorization: str = Header(None)):
    u = me(authorization)
    with db() as c:
        r = c.execute("SELECT * FROM cases WHERE id=?", (cid,)).fetchone()
        if not r: raise HTTPException(404, "Không thấy ca")
        if r["user_id"] != u["id"] and not u["is_admin"]: raise HTTPException(403, "Không có quyền xóa")
        c.execute("DELETE FROM cases WHERE id=?", (cid,))
    if r["model"]:
        try: os.remove(os.path.join(UP, r["model"]))
        except OSError: pass
    return {"ok": True}

app.mount("/", StaticFiles(directory="public", html=True), name="static")
