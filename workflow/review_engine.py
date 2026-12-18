"""Local SQLite reference implementation; not connected to Microsoft services."""
import sqlite3, csv, math
from pathlib import Path

class ReviewEngine:
    def __init__(self, source, db=":memory:"):
        self.db=sqlite3.connect(db)
        self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS forecasts(key TEXT PRIMARY KEY, original REAL NOT NULL, version TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY, key TEXT REFERENCES forecasts(key), amount REAL NOT NULL, reason TEXT NOT NULL, requester TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending', reviewer TEXT, decision_note TEXT);
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, id TEXT, action TEXT, actor TEXT, note TEXT, utc TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE UNIQUE INDEX IF NOT EXISTS one_approval ON requests(key) WHERE status='Approved';
        CREATE TRIGGER IF NOT EXISTS immutable_forecast BEFORE UPDATE ON forecasts BEGIN SELECT RAISE(ABORT,'Original immutable'); END;
        CREATE TRIGGER IF NOT EXISTS no_delete_forecast BEFORE DELETE ON forecasts BEGIN SELECT RAISE(ABORT,'Original immutable'); END;
        CREATE TRIGGER IF NOT EXISTS immutable_event BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'Audit immutable'); END;
        CREATE TRIGGER IF NOT EXISTS no_delete_event BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'Audit immutable'); END;
        """)
        with open(source,newline='') as file, self.db:
            for r in csv.DictReader(file):
                vals=(r['Title'],float(r['OriginalRevenueUSDMillions']),r['ForecastVersion'])
                self.db.execute("INSERT OR IGNORE INTO forecasts VALUES(?,?,?)",vals)
                old=self.db.execute("SELECT * FROM forecasts WHERE key=?",(vals[0],)).fetchone()
                if tuple(old)!=vals: raise ValueError("Conflicting immutable forecast key")
    def submit(self,id,key,amount,reason,requester):
        if not all(str(x).strip() for x in (id,key,reason,requester)) or not math.isfinite(amount) or amount<0: raise ValueError("Invalid submission")
        with self.db:
            if not self.db.execute("SELECT 1 FROM forecasts WHERE key=?",(key,)).fetchone(): raise KeyError(key)
            prev=self.db.execute("SELECT * FROM requests WHERE id=?",(id,)).fetchone()
            if prev:
                if tuple(prev[x] for x in ('key','amount','reason','requester'))!=(key,amount,reason,requester): raise ValueError("Conflicting request ID")
                return
            self.db.execute("INSERT INTO requests(id,key,amount,reason,requester) VALUES(?,?,?,?,?)",(id,key,amount,reason,requester))
            self.db.execute("INSERT INTO events(id,action,actor,note) VALUES(?,?,?,?)",(id,'Submitted',requester,reason))
    def decide(self,id,status,reviewer,note):
        if status not in ('Approved','Rejected') or not reviewer.strip() or not note.strip(): raise ValueError("Invalid decision")
        with self.db:
            r=self.db.execute("SELECT * FROM requests WHERE id=?",(id,)).fetchone()
            if not r: raise KeyError(id)
            if r['requester'].casefold()==reviewer.casefold(): raise ValueError("Requester cannot review own request")
            if r['status']!='Pending':
                if (r['status'],r['reviewer'],r['decision_note'])==(status,reviewer,note): return
                raise ValueError("Already decided")
            self.db.execute("UPDATE requests SET status=?,reviewer=?,decision_note=? WHERE id=? AND status='Pending'",(status,reviewer,note,id))
            self.db.execute("INSERT INTO events(id,action,actor,note) VALUES(?,?,?,?)",(id,status,reviewer,note))
    def effective(self,key):
        row=self.db.execute("SELECT f.original, COALESCE(r.amount,f.original) AS effective FROM forecasts f LEFT JOIN requests r ON r.key=f.key AND r.status='Approved' WHERE f.key=?",(key,)).fetchone()
        if not row: raise KeyError(key)
        return tuple(row)

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    e=ReviewEngine(root/'data/RevenueForecasts.csv')
    rows=e.db.execute("SELECT * FROM forecasts ORDER BY key LIMIT 3").fetchall()
    for i,r in enumerate(rows):
        e.submit(f'DEMO-{i+1}',r['key'],round(r['original']*1.03,2),"Hypothetical demand review",'Demo Analyst')
    e.decide('DEMO-1','Approved','Demo Reviewer','Synthetic acceptance')
    e.decide('DEMO-2','Rejected','Demo Reviewer','Synthetic rejection')
    with (root/'data/WorkflowDemo.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['RequestID','ForecastKey','Status','Original','Effective','EvidenceType'])
        for r in e.db.execute("SELECT * FROM requests ORDER BY id"):
            w.writerow([r['id'],r['key'],r['status'],*e.effective(r['key']),'Local simulation, not live approval'])
    print("Wrote 3 local demo decisions (one pending).")
