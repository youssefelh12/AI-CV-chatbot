# 🤖 AI CV Chatbot — Setup Guide

Een RAG-gebaseerde chatbot die jou vertegenwoordigt bij recruiters.

---

## 📁 Projectstructuur

```
ai-cv/
├── app.py                  ← De Streamlit app
├── requirements.txt        ← Python packages
├── data/
│   ├── cv.pdf              ← JOU CV (voeg zelf toe!)
│   ├── about_me.txt        ← Jouw persoonlijke info (invullen!)
│   └── github_projects.txt ← Jouw projecten & skills (invullen!)
└── .streamlit/
    └── secrets.toml        ← API key (lokaal, NIET uploaden naar GitHub!)
```

---

## 🚀 Stap-voor-stap setup

### Stap 1 — Vul je informatie in
1. Open `data/about_me.txt` → vervang alle `[...]` met jouw info
2. Open `data/github_projects.txt` → beschrijf jouw projecten
3. Zet jouw CV als `data/cv.pdf` in de map

### Stap 2 — OpenAI API key aanmaken
1. Ga naar [platform.openai.com](https://platform.openai.com)
2. Maak een account aan en ga naar **API Keys**
3. Klik **Create new secret key** en kopieer de key

### Stap 3 — Lokaal testen
Maak een bestand `.streamlit/secrets.toml` aan:
```toml
OPENAI_API_KEY = "sk-..."
```

Installeer packages en run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Stap 4 — Deployen op Streamlit Cloud
1. Maak een [GitHub account](https://github.com) als je die nog niet hebt
2. Maak een nieuwe **private** repository aan
3. Upload alle bestanden BEHALVE `.streamlit/secrets.toml`
   - ⚠️ Zet `cv.pdf` en je `.txt` bestanden wél op GitHub (geen gevoelige info)
4. Ga naar [share.streamlit.io](https://share.streamlit.io)
5. Klik **New app** → koppel je GitHub repo → kies `app.py`
6. Ga naar **Advanced settings → Secrets** en voeg toe:
   ```
   OPENAI_API_KEY = "sk-..."
   ```
7. Klik **Deploy** → na 1-2 minuten heb je een live link! 🎉

---

## 🎨 Personaliseer de app

In `app.py`, bovenaan:
```python
YOUR_NAME = "Youssef"  # ← Verander naar jouw naam
```

De skills badges aanpassen (regel ~85 in app.py):
```html
<span class="badge">🐍 Python</span>
```
Voeg je eigen skills toe of verwijder wat niet klopt.

---

## 💸 Kosten
- OpenAI embeddings: ~$0.001 per document laden (eenmalig)
- GPT-4o-mini per vraag: ~$0.0002 per vraag
- Voor een recruiter die 10-15 vragen stelt: **minder dan €0.01 totaal**

