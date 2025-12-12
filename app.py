from flask import Flask, request, jsonify, render_template, g
import sqlite3, os
app = Flask(__name__, static_folder='static', template_folder='templates')
DB='kb.db'

def get_db():
    db = getattr(g, '_db', None)
    if db is None:
        db = g._db = sqlite3.connect(DB)
        db.row_factory = sqlite3.Row
    return db
def init_db():
    db=get_db(); cur=db.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS kb (id INTEGER PRIMARY KEY, question TEXT, answer TEXT, tags TEXT)''')
    # insert sample data
    cur.execute("SELECT COUNT(*) as c FROM kb")
    if cur.fetchone()['c']==0:
        samples=[('How to reset password','Click "Forgot password" and follow steps','password,login'),('How to add a user','Go to Admin -> Users -> Add User','user,admin')]
        cur.executemany("INSERT INTO kb (question,answer,tags) VALUES (?,?,?)", samples)
    db.commit()

@app.before_request
def before():
    init_db()

@app.teardown_appcontext
def close(e=None):
    db=getattr(g,'_db',None)
    if db: db.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/search')
def search():
    q = request.args.get('q','').lower()
    db=get_db(); cur=db.cursor()
    # simple keyword search in question or tags
    cur.execute("SELECT id,question,answer FROM kb WHERE lower(question) LIKE ? OR lower(tags) LIKE ? LIMIT 10", ('%'+q+'%','%'+q+'%'))
    rows = [dict(x) for x in cur.fetchall()]
    return jsonify(rows)

@app.route('/api/kb', methods=['GET','POST'])
def kb():
    db=get_db(); cur=db.cursor()
    if request.method=='GET':
        cur.execute("SELECT * FROM kb ORDER BY id DESC")
        return jsonify([dict(x) for x in cur.fetchall()])
    data = request.json or {}
    cur.execute("INSERT INTO kb (question,answer,tags) VALUES (?,?,?)", (data.get('question'), data.get('answer'), data.get('tags')))
    db.commit()
    return jsonify({'ok':True})

if __name__=='__main__':
    app.run(debug=True)
