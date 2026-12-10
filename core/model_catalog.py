"""Local reference catalog. Entries are hints, never firmware authorization."""
import sqlite3, os, json
from pathlib import Path
from contextlib import closing

def norm(s): return ' '.join(str(s or '').casefold().split())

def default_path():
    return Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'.local/share')))/'RA-Celular'/'models.sqlite3'

class Catalog:
    def __init__(self, path=None):
        self.path=Path(path or default_path()); self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(sqlite3.connect(self.path)) as c, c:
            c.execute('CREATE TABLE IF NOT EXISTS models (brand TEXT, model TEXT, cpu TEXT, source TEXT, PRIMARY KEY(brand,model))')
            seed=json.loads((Path(__file__).resolve().parents[1]/'database'/'models.json').read_text(encoding='utf-8'))
            c.executemany('INSERT OR IGNORE INTO models VALUES (?,?,?,?)',[(norm(b),norm(m),p,'initial_unverified') for b,m,p in seed])
    def search(self, query='', limit=100):
        q=norm(query); limit=max(1,min(int(limit),500))
        with closing(sqlite3.connect(self.path)) as c:
            c.row_factory=sqlite3.Row
            return [dict(r) for r in c.execute('SELECT * FROM models WHERE instr(brand || ? || model || ? || cpu, ?) > 0 ORDER BY brand,model LIMIT ?',(' ',' ',q,limit))]
    def match(self, brand, model):
        with closing(sqlite3.connect(self.path)) as c:
            c.row_factory=sqlite3.Row
            r=c.execute('SELECT * FROM models WHERE brand=? AND model=?',(norm(brand),norm(model))).fetchone()
            return dict(r) if r else None
    def upsert(self, brand, model, cpu='', source='operator_unverified'):
        if not norm(brand) or not norm(model): raise ValueError('Marca y modelo requeridos')
        with closing(sqlite3.connect(self.path)) as c, c:
            c.execute('INSERT OR REPLACE INTO models VALUES (?,?,?,?)',(norm(brand),norm(model),norm(cpu),str(source)))
