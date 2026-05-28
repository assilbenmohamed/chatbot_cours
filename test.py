# test.py - Test Groq API (gratuit)
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

print("🔍 Test de connexion à Groq...")
print(f"✅ Clé trouvée : {api_key[:15]}...")

try:
    client = Groq(api_key=api_key)
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",  # Modèle gratuit très performant
        messages=[{"role": "user", "content": "Dis 'Ca marche !' en français"}],
        max_tokens=30
    )
    
    print(f"✅ SUCCÈS ! Réponse : {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ Erreur : {e}")