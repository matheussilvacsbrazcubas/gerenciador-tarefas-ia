import os


# Copie este arquivo para configAPI.py se quiser configurar manualmente.
# O ideal é usar variável de ambiente:
# set GROQ_API_KEY=sua_chave_aqui
API_KEY = os.getenv("GROQ_API_KEY", "")
