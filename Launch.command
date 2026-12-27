#!/bin/zsh
cd "$(dirname "$0")"
if [[ -x .venv/bin/python ]]; then
  exec .venv/bin/python -m streamlit run app.py
elif [[ -x /opt/anaconda3/bin/python ]]; then
  exec /opt/anaconda3/bin/python -m streamlit run app.py
else
  exec python3 -m streamlit run app.py
fi
