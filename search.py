import sqlite3
from array import array
from functools import lru_cache
from build import DB

@lru_cache(maxsize=4)
def matches(keyword, author, title):
    conditions, args = [], []
    for field, value in [('author', author), ('title', title)]:
        if value and value.strip():
            conditions.append(field + '=?')
            args.append(value)
    if keyword and keyword.strip():
        conditions.append('instr(sentence,?)>0')
        args.append(keyword)
    if not conditions:
        return ()
    db = sqlite3.connect(DB)
    sql = 'select id from lines where ' + ' and '.join(conditions) + ' order by id'
    return array('q', (row[0] for row in db.execute(sql, args)))

def search(q):
    ids = matches(*(q.get(k, '') for k in ('keyword','author','title')))
    if not ids:
        return dict(count=0, page=1, pages=1, rows=[])
    pages = max(1, (len(ids)+19)//20)
    page = min(pages, max(1, int(q.get('page','1'))))
    batch = ids[(page-1)*20:page*20]
    marks = ','.join('?' for _ in batch)
    rows = sqlite3.connect(DB).execute(f'select * from lines where id in ({marks}) order by id', batch).fetchall()
    return dict(count=len(ids), page=page, pages=pages, rows=rows)

