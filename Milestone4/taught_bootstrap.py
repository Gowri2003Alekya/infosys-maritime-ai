"""Import missing starter answers atomically, without model loading."""
import csv, sqlite3, datetime
from pathlib import Path

def seed(db_path, csv_path=None):
    path = csv_path or Path(__file__).with_name('taught_seed.csv')
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    with sqlite3.connect(db_path, timeout=30) as c:
        c.execute('CREATE TABLE IF NOT EXISTS copilot_taught(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, q TEXT, answer TEXT, keywords TEXT, by TEXT)')
        c.execute('BEGIN IMMEDIATE')
        have = {q.strip().lower() for (q,) in c.execute('SELECT q FROM copilot_taught')}
        n = 0
        for r in rows:
            q, a = r['question'].strip()[:300], r['answer'].strip()[:3000]
            if q.lower() in have or len(q)<4 or len(a)<10: continue
            c.execute('INSERT INTO copilot_taught(ts,q,answer,keywords,by) VALUES(?,?,?,?,?)', (datetime.datetime.now().isoformat(timespec='seconds'),q,a,r.get('keywords','')[:300],'Team-03 starter set'))
            have.add(q.lower()); n += 1
        total = c.execute('SELECT COUNT(*) FROM copilot_taught').fetchone()[0]
    return n,total
