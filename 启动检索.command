#!/bin/zsh
cd "${0:A:h}"
if [[ -x ../../.venv/bin/python ]]; then
  exec ../../.venv/bin/python -m streamlit run app.py
fi
exec python3 -m streamlit run app.py
