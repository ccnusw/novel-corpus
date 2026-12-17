# 现当代小说语料库

本地在本目录执行 `python3 -m pip install -r requirements.txt`，然后执行 `python3 -m streamlit run app.py`，或双击启动检索.command。

部署到 Streamlit Community Cloud 时，将本目录作为仓库根目录，提交 app.py、build.py、search.py、requirements.txt、.streamlit/config.toml、.gitignore 及 data 下全部六个分片。使用 Git 推送，入口选择 app.py。原 CSV 和生成的 SQLite 不需要提交。分片包含完整原文，公开仓库或应用前请确认作品传播授权。

首次启动会在本地磁盘生成约 892 MiB 的 SQLite 数据库，构建过程还需临时空间。检索每页显示 20 条，输入页码按回车跳转。关键词按原文连续匹配，区分大小写，多个条件同时满足才返回。
