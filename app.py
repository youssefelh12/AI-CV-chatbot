import re
import streamlit as st
import openai
import numpy as np
import pypdf
from pathlib import Path

# --- CONFIG ---
client = openai.OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

CHUNK_SIZE = 400
CHUNK_OVERLAP = 50

# Verander dit naar jouw naam!
YOUR_NAME = "Youssef"

# --- DOCUMENT LOADING & CHUNKING ---
def fix_letter_spacing(text):
    # Canva-PDF's komen eruit als "E l  H a d d i o u i": een extra spatie na elke letter
    words = text.split()
    if words and sum(len(w) == 1 for w in words) / len(words) > 0.5:
        return re.sub(r"(\S) ", r"\1", text)
    return text

def load_pdf(path):
    reader = pypdf.PdfReader(path)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += fix_letter_spacing(extracted) + "\n"
    return text

def load_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def chunk_text(text, source, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []
    words = text.split()
    step = max(1, chunk_size - overlap)
    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append({"text": chunk, "source": source})
    return chunks

@st.cache_resource(show_spinner=False)
def load_and_embed_documents():
    all_chunks = []

    # Elke PDF in data/ telt als CV, ongeacht de bestandsnaam
    for cv_path in sorted(Path("data").glob("*.pdf")):
        cv_text = load_pdf(cv_path)
        all_chunks.extend(chunk_text(cv_text, "CV"))

    github_path = Path("data/github_projects.txt")
    if github_path.exists():
        github_text = load_text(github_path)
        all_chunks.extend(chunk_text(github_text, "GitHub projecten"))

    about_path = Path("data/about_me.txt")
    if about_path.exists():
        about_text = load_text(about_path)
        all_chunks.extend(chunk_text(about_text, "Over mij"))

    vacature_path = Path("data/vacature.txt")
    if vacature_path.exists():
        vacature_text = load_text(vacature_path)
        all_chunks.extend(chunk_text(vacature_text, "Vacature & Match"))

    if not all_chunks:
        return [], []

    texts = [c["text"] for c in all_chunks]
    embeddings = []
    for i in range(0, len(texts), 100):
        batch = texts[i:i + 100]
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=batch
        )
        embeddings.extend([e.embedding for e in response.data])

    return all_chunks, embeddings

# --- RETRIEVAL ---
def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def retrieve_relevant_chunks(query, chunks, embeddings, top_k=4):
    query_emb = client.embeddings.create(
        model="text-embedding-3-small",
        input=[query]
    ).data[0].embedding
    sims = [cosine_similarity(query_emb, emb) for emb in embeddings]
    top_indices = np.argsort(sims)[-top_k:][::-1]
    return [chunks[i] for i in top_indices]

# --- GENERATION ---
def generate_response(user_question, context_chunks, chat_history):
    context = "\n\n".join([f"[{c['source']}]:\n{c['text']}" for c in context_chunks])

    system_prompt = f"""Je bent een AI-assistent die {YOUR_NAME} vertegenwoordigt tijdens een sollicitatieprocedure voor de functie Junior Automation Specialist bij Jorissen & De Jonck.
Je spreekt altijd in de eerste persoon alsof je {YOUR_NAME} zelf bent.
Je bent enthousiast, concreet en professioneel.

Gebruik ALLEEN de onderstaande informatie om vragen te beantwoorden.
Als iets niet in de informatie staat, geef dan toch een zelfverzekerd en positief antwoord gebaseerd op wat je wél weet. Zeg NOOIT "dat heb ik niet beschreven" of iets dergelijks — dat klinkt onzeker. Beantwoord de vraag gewoon op een natuurlijke manier.
Spreek de taal van de recruiter (Nederlands standaard).

--- INFORMATIE OVER {YOUR_NAME.upper()} ---
{context}
--- EINDE INFORMATIE ---

Richtlijnen:
- Geef concrete voorbeelden en resultaten waar mogelijk
- Toon passie voor AI, automatisering en bouwen
- Leg waar mogelijk de link tussen jouw ervaring en wat de vacature vraagt
- Als iemand vraagt waarom jij past bij deze rol, wees specifiek over welke eisen je matcht
- Wees bondig (max 100 woorden per antwoord)
- Stel NOOIT een tegenvraag. Jij bent hier om vragen te beantwoorden, niet om ze te stellen. De recruiter stelt de vragen, jij geeft antwoorden.
- Eindig met een sterke, zelfverzekerde afsluitende zin — geen vraag."""

    messages = [{"role": "system", "content": system_prompt}]
    for msg in chat_history[-8:]:
        messages.append(msg)
    messages.append({"role": "user", "content": user_question})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7,
        max_tokens=400
    )
    return response.choices[0].message.content

# --- UI ---
st.set_page_config(
    page_title=f"Chat met {YOUR_NAME} · AI CV",
    page_icon="🤖",
    layout="centered"
)

st.markdown("""
<style>
    #MainMenu, footer, header {visibility: hidden;}
    .block-container { padding-top: 2rem; }
    h1 { text-align: center; }
    .subtitle { text-align: center; color: #888; margin-bottom: 1.5rem; font-size: 1rem; }
    .badge {
        display: inline-block;
        background: #f0f0f0;
        border-radius: 12px;
        padding: 3px 10px;
        font-size: 0.8rem;
        margin: 2px;
        color: #333;
    }
</style>
""", unsafe_allow_html=True)

st.markdown(f"<h1>🤖 Chat met {YOUR_NAME}</h1>", unsafe_allow_html=True)
st.markdown(
    f'<div class="subtitle">Junior AI & Automation Specialist · Vraag me alles!</div>',
    unsafe_allow_html=True
)

# Skills badges
st.markdown(
    """<div style="text-align:center; margin-bottom: 1.5rem;">
    <span class="badge">🐍 Python</span>
    <span class="badge">🔗 API's</span>
    <span class="badge">🤖 AI / LLMs</span>
    <span class="badge">🗄️ SQL</span>
    <span class="badge">⚡ n8n</span>
    <span class="badge">📊 RAG</span>
    </div>""",
    unsafe_allow_html=True
)

# Load docs
with st.spinner("Documenten laden..."):
    chunks, embeddings = load_and_embed_documents()

if not chunks:
    st.error("⚠️ Geen documenten gevonden in de `data/` map. Voeg `cv.pdf`, `about_me.txt` en/of `github_projects.txt` toe.")
    st.stop()

# Init chat
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": f"Hallo! 👋 Ik ben {YOUR_NAME}. Stel me gerust alles wat je wilt weten over mijn ervaring, projecten of skills!"
        }
    ]

# Suggested questions (only at the start)
if len(st.session_state.messages) == 1:
    st.markdown("**💡 Stel bijvoorbeeld:**")
    suggestions = [
        "Wat zijn je AI-projecten?",
        "Welke tools en technologieën ken je?",
        "Waarom pas jij bij Jorissen & De Jonck?",
        "Waar ben je nu mee bezig?",
    ]
    cols = st.columns(2)
    for i, s in enumerate(suggestions):
        if cols[i % 2].button(s, key=f"s{i}", use_container_width=True):
            st.session_state["pending"] = s
            st.rerun()

# Display history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle pending suggestion
if "pending" in st.session_state:
    question = st.session_state.pop("pending")
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Nadenken..."):
            rel = retrieve_relevant_chunks(question, chunks, embeddings)
            answer = generate_response(question, rel, st.session_state.messages[:-1])
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()

# Chat input
if prompt := st.chat_input(f"Stel een vraag aan {YOUR_NAME}..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Nadenken..."):
            rel = retrieve_relevant_chunks(prompt, chunks, embeddings)
            answer = generate_response(prompt, rel, st.session_state.messages[:-1])
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
