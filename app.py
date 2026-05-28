# app.py - Version Groq (100% gratuit, fonctionne)
import streamlit as st
from groq import Groq
import PyPDF2
import docx
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

st.set_page_config(page_title="Chatbot Assistant", page_icon="📚", layout="wide")
st.title("📚 Chatbot Intelligent - Assistant de Cours")

if "contenu_cours" not in st.session_state:
    st.session_state.contenu_cours = ""
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📤 Uploader votre cours")
    fichier = st.file_uploader("PDF, DOCX, TXT", type=['pdf', 'docx', 'txt'])
    
    def lire_fichier(f):
        if f.type == "application/pdf":
            texte = ""
            for page in PyPDF2.PdfReader(f).pages:
                texte += page.extract_text()
            return texte
        elif f.type == "text/plain":
            return f.read().decode('utf-8')
        elif "docx" in f.type:
            doc = docx.Document(f)
            return "\n".join([p.text for p in doc.paragraphs])
        return ""
    
    if fichier:
        contenu = lire_fichier(fichier)
        if contenu:
            st.session_state.contenu_cours = contenu
            st.success(f"✅ Chargé ! {len(contenu)} caractères")
    
    if not API_KEY:
        st.error("❌ Clé API Groq manquante")

if not st.session_state.contenu_cours:
    st.info("👆 Uploadez votre cours dans la barre latérale")
else:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    question = st.chat_input("Posez votre question...")
    
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        
        # RAG simple
        mots = question.lower().split()
        paragraphes = st.session_state.contenu_cours.split('\n')
        contexte = ""
        for p in paragraphes:
            if any(mot in p.lower() for mot in mots if len(mot)>2):
                contexte += p + "\n"
                if len(contexte) > 800:
                    break
        
        if not contexte:
            contexte = st.session_state.contenu_cours[:800]
        
        prompt = f"""Cours: {contexte}
Question: {question}
Réponds uniquement avec le cours. Si pas dans le cours, dis 'Info non trouvée'."""

        try:
            client = Groq(api_key=API_KEY)
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            reponse = response.choices[0].message.content
        except Exception as e:
            reponse = f"Erreur: {e}"
        
        with st.chat_message("assistant"):
            st.markdown(reponse)
        st.session_state.messages.append({"role": "assistant", "content": reponse})