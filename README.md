# Advanced-DB-Final
Using what I learned from KSU's Advanced Database Design course to create an streamlit page where a user can build a team of Pokemon and analyze statistics between Pokemon from a Kaggle dataset.

Dataset imported from Kaggle:
https://www.kaggle.com/datasets/shreyasur965/pokemon-go

Commands:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
read -rs MONGODB_URI && export MONGODB_URI
python load_data.py
python -m streamlit run app.py
```