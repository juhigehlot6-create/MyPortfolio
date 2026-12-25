from flask import Flask, request, redirect, session
import sqlite3, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "mamta123"
os.makedirs("uploads", exist_ok=True)

def db():
    con = sqlite3.connect("database.db")
    con.row_factory = sqlite3.Row
    return con

con = db()
con.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, city TEXT, password TEXT, resume TEXT)")
con.execute("CREATE TABLE IF NOT EXISTS friends(id INTEGER PRIMARY KEY, user_email TEXT, name TEXT, email TEXT)")
con.commit(); con.close()

style = """
<style>
*{box-sizing:border-box} body{font-family:'Segoe UI',Arial;margin:0;background:linear-gradient(135deg,#eef2ff,#fdf2f8);min-height:100vh}
.top{background:linear-gradient(90deg,#14285a,#6d28d9);color:white;padding:22px;text-align:center}
.top h1{margin:0;font-size:28px} .top p{margin:5px 0 0;color:#fcd9b8}
.box{max-width:650px;margin:35px auto;background:white;padding:30px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
.avatar{width:75px;height:75px;border-radius:50%;background:linear-gradient(135deg,#f97316,#db2777);color:white;font-size:32px;font-weight:bold;display:flex;align-items:center;justify-content:center;margin:auto}
h2{text-align:center;color:#14285a} h3{color:#6d28d9;margin-top:28px}
input{width:100%;padding:13px;margin:8px 0;border:1px solid #ddd;border-radius:10px}
button{width:100%;padding:13px;margin:10px 0;background:linear-gradient(90deg,#14285a,#6d28d9);color:white;border:0;border-radius:10px;font-size:16px;cursor:pointer}
button:hover{opacity:.9} a{color:#db2777;text-decoration:none;font-weight:bold}
.info{background:#f8fafc;padding:15px;border-radius:12px;line-height:1.8}
.chip{background:#ede9fe;color:#6d28d9;padding:6px 13px;border-radius:20px;display:inline-block;margin:4px;font-size:14px}
li{background:#f8fafc;margin:8px 0;padding:12px;border-radius:10px;list-style:none}
ul{padding:0} .center{text-align:center}
</style>
<div class=top><h1>Mamta Gehlot</h1><p>UI/UX Designer | Frontend Developer | CDGI, Indore</p>
<p id=clock></p></div>
<script>
function showTime(){
  let now = new Date();
  document.getElementById('clock').innerText =
    now.toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'})
    + ' | ' + now.toLocaleTimeString('en-IN');
}
showTime(); setInterval(showTime,1000);
</script>
"""

@app.route("/")
def home():
    if "email" in session: return redirect("/workspace")
    return style + """<div class=box><div class=avatar>M</div><h2>Welcome Back</h2>
    <form method=post action=/login>
    <input name=email placeholder=Email required>
    <input name=password type=password placeholder=Password required>
    <button>Login</button></form>
    <p class=center>New user? <a href=/register>Create Account</a></p></div>"""

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        con = db()
        try:
            con.execute("INSERT INTO users(name,email,city,password) VALUES(?,?,?,?)",
            (request.form["name"], request.form["email"], request.form["city"], request.form["password"]))
            con.commit()
        except: return style + "<div class=box><h2>Email already registered</h2><p class=center><a href=/>Login</a></p></div>"
        con.close(); return redirect("/")
    return style + """<div class=box><h2>Create Account</h2>
    <form method=post>
    <input name=name placeholder="Full Name" required>
    <input name=email placeholder=Email required>
    <input name=city placeholder=City required>
    <input name=password type=password placeholder=Password required>
    <button>Create Account</button></form>
    <p class=center>Already have account? <a href=/>Login</a></p></div>"""

@app.route("/login", methods=["POST"])
def login():
    con = db()
    user = con.execute("SELECT * FROM users WHERE email=? AND password=?",
    (request.form["email"], request.form["password"])).fetchone()
    con.close()
    if user:
        session["email"] = user["email"]
        return redirect("/workspace")
    return style + "<div class=box><h2>Wrong email or password</h2><p class=center><a href=/>Try again</a></p></div>"

@app.route("/workspace")
def workspace():
    if "email" not in session: return redirect("/")
    con = db()
    user = con.execute("SELECT * FROM users WHERE email=?", (session["email"],)).fetchone()
    friends = con.execute("SELECT * FROM friends WHERE user_email=?", (session["email"],)).fetchall()
    con.close()
    friend_html = "".join([f"<li><b>{f['name']}</b><br>{f['email']}</li>" for f in friends]) or "<li>No friends yet, add your first connection</li>"
    resume = f"Uploaded: <b>{user['resume']}</b>" if user["resume"] else "No resume uploaded yet"
    return style + f"""<div class=box>
    <div class=avatar>{user['name'][0].upper()}</div>
    <h2>{user['name']}</h2>
    <p class=center>UI/UX Designer | Frontend Developer</p>
    <div class=info>
    <b>Email:</b> {user['email']}<br>
    <b>City:</b> {user['city']}<br>
    <b>College:</b> CDGI, Indore | B.Tech CSE 3rd Year<br>
    <b>Resume:</b> {resume}
    </div>
    <h3>My Skills</h3>
    <span class=chip>UI/UX Design</span><span class=chip>Figma</span><span class=chip>HTML</span>
    <span class=chip>CSS</span><span class=chip>JavaScript</span><span class=chip>Python Flask</span>
    <span class=chip>C++</span><span class=chip>Java</span>
    <h3>Add Your Resume</h3>
    <form method=post action=/upload enctype=multipart/form-data>
    <input type=file name=resume accept=.pdf,.png,.jpg required>
    <button>Upload Resume</button></form>
    <h3>Add Friend / Connection</h3>
    <form method=post action=/add_friend>
    <input name=name placeholder="Friend Name" required>
    <input name=email placeholder="Friend Email" required>
    <button>Add Friend</button></form>
    <h3>Friend List ({len(friends)})</h3><ul>{friend_html}</ul>
    <p class=center><a href=/logout>Logout</a></p></div>"""

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["resume"]
    name = secure_filename(file.filename)
    file.save(os.path.join("uploads", name))
    con = db()
    con.execute("UPDATE users SET resume=? WHERE email=?", (name, session["email"]))
    con.commit(); con.close()
    return redirect("/workspace")

@app.route("/add_friend", methods=["POST"])
def add_friend():
    con = db()
    con.execute("INSERT INTO friends(user_email,name,email) VALUES(?,?,?)",
    (session["email"], request.form["name"], request.form["email"]))
    con.commit(); con.close()
    return redirect("/workspace")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)