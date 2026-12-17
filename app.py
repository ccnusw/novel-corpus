from html import escape
import sqlite3
import streamlit as st
from build import prepare, DB
from search import search

st.set_page_config(page_title="现当代小说语料库", page_icon="📖", layout="wide")

@st.cache_resource(show_spinner="首次启动，正在建立语料索引，请稍候…")
def catalog():
    prepare()
    return sqlite3.connect(DB).execute("select * from books order by author,title").fetchall()

books = catalog()
authors = list(dict.fromkeys(b[0] for b in books))
st.html(f"""
<style>
.stMainBlockContainer{{max-width:1140px;padding-top:3.7rem}}
.banner{{background:linear-gradient(115deg,#103f3b,#34776a);padding:30px;border-radius:15px;color:#fff8e7;margin-bottom:6px}}
.banner strong{{font: bold clamp(24px,4vw,38px) 'Songti SC',serif;letter-spacing:.08em}}
.banner div{{margin-top:12px;color:#eee2bf;font-size:14px}}
.line{{border-bottom:1px solid #dcded7;padding:9px 5px 18px;overflow-wrap:anywhere}}
.line small{{color:#71807d}}.line b{{color:#176457}}
.line div{{font:18px/1.85 'Songti SC',serif;margin-top:6px;white-space:pre-wrap}}
mark{{background:#ffe29c;color:#693912;border-radius:3px}}
</style>
<div class="banner"><strong>“现当代小说语料库”检索系统</strong>
<div>{sum(b[2] for b in books):,} 条语料　 /　 {len(authors)} 位作者　 /　 {len(books)} 部作品</div></div>
""")
state = st.session_state
state.setdefault('query', None)
state.setdefault('page', 1)

def submit():
    state.query = {k:(state.get(k) or '').strip() for k in ('keyword','author','title')}
    state.page = 1

def reset():
    state.keyword = ''
    state.author = state.title = None
    state.query = None
    state.page = 1

def move(n):
    state.page = n

with st.container(border=True):
    k,a,t = st.columns([2,1,1.4])
    k.text_input('关键词', placeholder='输入句子中的字词或短语', key='keyword')
    author = a.selectbox('作者', authors, index=None, placeholder='请选择作者', key='author')
    titles = [b[1] for b in books if not author or b[0]==author]
    t.selectbox('作品名', titles, index=None, placeholder='请选择作品', key='title')
    left,right = st.columns([3,1])
    left.button('检索', type='primary', on_click=submit, use_container_width=True)
    right.button('重置', on_click=reset, use_container_width=True)

if state.query is None:
    st.stop()
if not any(state.query.values()):
    st.warning('请至少填写或选择“关键词”“作者”“作品名”中的一项。')
    st.stop()

result = search(dict(state.query,page=state.page))
p,n = result['page'],result['pages']
state.page = p
st.write(f"**共 {result['count']:,} 条语料**　 ·　 第 {p:,} / {n:,} 页")
if not result['count']:
    st.info('未找到匹配的句子，请调整检索条件。')
if n>1:
    first,prev,jump,nxt,last = st.columns(5)
    jump.number_input('跳转页码',1,n,key='page',label_visibility='collapsed')
    for col,label,target in [(first,'首页',1),(prev,'上一页',p-1),(nxt,'下一页',p+1),(last,'末页',n)]:
        col.button(label,on_click=move,args=(target,),disabled=target==p or not 1<=target<=n,use_container_width=True)

word = state.query.get('keyword')
for no,s,author,title,length in result['rows']:
    sentence = (f'<mark>{escape(word)}</mark>'.join(map(escape,s.split(word))) if word else escape(s))
    st.html(f'<div class="line"><small><b>{escape(author)} 《{escape(title)}》</b>　·　{length} 字　·　序号 {no}</small><div>{sentence}</div></div>')
