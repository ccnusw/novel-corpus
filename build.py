import csv
import gzip
import tempfile
import shutil
from contextlib import contextmanager
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / '语料库.csv'
DB = ROOT / '语料.sqlite'

@contextmanager
def source_file():
    if SOURCE.exists():
        with SOURCE.open(encoding='utf-8-sig', newline='') as f:
            yield f
    else:
        with tempfile.TemporaryFile() as archive:
            for part in sorted((ROOT/'data').glob('corpus.gz.*')):
                with part.open('rb') as f:
                    shutil.copyfileobj(f, archive)
            archive.seek(0)
            with gzip.open(archive, 'rt', encoding='utf-8-sig', newline='') as f:
                yield f

def prepare():
    if DB.exists() and DB.stat().st_mtime_ns >= max(p.stat().st_mtime_ns for p in ([SOURCE] if SOURCE.exists() else (ROOT/"data").glob("corpus.gz.*"))):
        return
    print('正在创建本地索引，请稍候…', flush=True)
    temp = DB.with_suffix('.tmp')
    temp.unlink(missing_ok=True)
    con = sqlite3.connect(temp)
    con.executescript("""
    pragma journal_mode=off;
    pragma synchronous=off;
    create table lines(id integer primary key, sentence text, author text, title text, length integer);
    """)
    with source_file() as f:
        rows = csv.reader(f)
        assert next(rows) == ['序号','句子','作者','作品名','字数']
        con.executemany('insert into lines values(?,?,?,?,?)', rows)
    con.executescript("""
    create index by_author on lines(author);
    create index by_title on lines(title);
    create table books as select author,title,count(*) as n from lines group by author,title;
    """)
    print(con.execute('select sum(n),count(distinct author),count(*) from books').fetchone())
    con.close()
    temp.replace(DB)

if __name__ == '__main__':
    prepare()
