# ==============================
# IMPORTAÇÕES
# ==============================
import json
import sqlite3
import tkinter as tk
from tkinter import messagebox

import requests

from configAPI import API_KEY


# ==============================
# FUNÇÃO DE IA
# ==============================
def analisar_tarefa(texto):
    if not API_KEY:
        messagebox.showwarning(
            "Chave da API não configurada",
            "Configure a variável de ambiente GROQ_API_KEY para usar a IA."
        )
        return "Outro", "Média"

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
Classifique a tarefa abaixo:

Tarefa: {texto}

Responda apenas neste formato:
Categoria: X
Prioridade: Y

Categorias possíveis:
Estudo, Trabalho, Casa, Pessoal

Prioridades possíveis:
Alta, Média, Baixa
"""

    data = {
        "model": "openai/gpt-oss-120b",
        "messages": [{"role": "user", "content": prompt}]
    }

    try:
        response = requests.post(url, headers=headers, data=json.dumps(data), timeout=20)
        response.raise_for_status()
        resultado = response.json()
        resposta = resultado["choices"][0]["message"]["content"]

        categoria = "Outro"
        prioridade = "Média"

        for linha in resposta.split("\n"):
            if "Categoria" in linha and ":" in linha:
                categoria = linha.split(":", 1)[1].strip()
            if "Prioridade" in linha and ":" in linha:
                prioridade = linha.split(":", 1)[1].strip()

        return categoria, prioridade

    except (requests.RequestException, KeyError, IndexError, ValueError) as erro:
        messagebox.showerror(
            "Erro na IA",
            f"Não foi possível analisar a tarefa com IA.\n\nDetalhes: {erro}"
        )
        return "Outro", "Média"


# ==============================
# BANCO DE DADOS
# ==============================
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tarefas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT NOT NULL,
    categoria TEXT NOT NULL,
    prioridade TEXT NOT NULL,
    status TEXT NOT NULL
)
""")
conn.commit()


# ==============================
# FUNÇÕES
# ==============================
def adicionar_tarefa_comum():
    descricao = entrada.get().strip()

    if not descricao:
        messagebox.showwarning("Campo vazio", "Digite uma tarefa antes de cadastrar.")
        return

    cursor.execute("""
    INSERT INTO tarefas (descricao, categoria, prioridade, status)
    VALUES (?, ?, ?, ?)
    """, (
        descricao,
        "Não classificada",
        "Não definida",
        "Pendente"
    ))

    conn.commit()
    entrada.delete(0, tk.END)
    atualizar_lista()


def adicionar_tarefa_ia():
    descricao = entrada.get().strip()

    if not descricao:
        messagebox.showwarning("Campo vazio", "Digite uma tarefa antes de cadastrar.")
        return

    categoria, prioridade = analisar_tarefa(descricao)

    cursor.execute("""
    INSERT INTO tarefas (descricao, categoria, prioridade, status)
    VALUES (?, ?, ?, ?)
    """, (
        descricao,
        categoria,
        prioridade,
        "Pendente"
    ))

    conn.commit()

    label_resultado.config(
        text=f"Categoria: {categoria} | Prioridade: {prioridade}"
    )

    entrada.delete(0, tk.END)
    atualizar_lista()


def atualizar_lista():
    lista.delete(0, tk.END)

    cursor.execute("SELECT * FROM tarefas ORDER BY id")
    tarefas = cursor.fetchall()

    for tarefa in tarefas:
        texto = f"{tarefa[0]} | {tarefa[1]} | {tarefa[2]} | {tarefa[3]} | {tarefa[4]}"

        # Cor por prioridade para facilitar a visualização.
        if tarefa[3] == "Alta":
            lista.insert(tk.END, texto)
            lista.itemconfig(tk.END, {'fg': 'red'})
        elif tarefa[3] == "Média":
            lista.insert(tk.END, texto)
            lista.itemconfig(tk.END, {'fg': 'orange'})
        else:
            lista.insert(tk.END, texto)


def concluir_tarefa():
    selecionado = lista.curselection()

    if not selecionado:
        messagebox.showwarning("Nenhuma seleção", "Selecione uma tarefa para concluir.")
        return

    item = lista.get(selecionado)
    id_tarefa = item.split(" | ")[0]

    cursor.execute(
        "UPDATE tarefas SET status = ? WHERE id = ?",
        ("Concluída", id_tarefa)
    )
    conn.commit()

    atualizar_lista()


def remover_tarefa():
    selecionado = lista.curselection()

    if not selecionado:
        messagebox.showwarning("Nenhuma seleção", "Selecione uma tarefa para remover.")
        return

    item = lista.get(selecionado)
    id_tarefa = item.split(" | ")[0]

    cursor.execute(
        "DELETE FROM tarefas WHERE id = ?",
        (id_tarefa,)
    )
    conn.commit()

    atualizar_lista()


def comparar_agente():
    texto = entrada.get().strip()

    if not texto:
        messagebox.showwarning("Campo vazio", "Digite uma tarefa para comparar.")
        return

    mensagem_comum = "Sistema comum:\nTarefa cadastrada sem análise automática."

    categoria, prioridade = analisar_tarefa(texto)

    mensagem_ia = f"""
Agente de IA:
Categoria: {categoria}
Prioridade: {prioridade}
"""

    explicacao = """
Diferença:
- O sistema comum apenas salva a tarefa.
- O agente analisa o texto, entende o contexto e toma uma decisão automaticamente.
"""

    messagebox.showinfo(
        "Comparação",
        f"{mensagem_comum}\n\n{mensagem_ia}\n{explicacao}"
    )


def fechar_programa():
    conn.close()
    janela.destroy()


# ==============================
# INTERFACE
# ==============================
janela = tk.Tk()
janela.title("Gerenciador Inteligente")
janela.geometry("600x500")
janela.protocol("WM_DELETE_WINDOW", fechar_programa)

titulo = tk.Label(janela, text="Gerenciador de Tarefas com IA", font=("Arial", 14, "bold"))
titulo.pack(pady=10)

entrada = tk.Entry(janela, width=60)
entrada.pack(pady=10)

# Botões organizados.
frame_botoes = tk.Frame(janela)
frame_botoes.pack()

tk.Button(
    frame_botoes,
    text="Tarefa comum",
    width=20,
    command=adicionar_tarefa_comum
).grid(row=0, column=0, padx=5, pady=5)

tk.Button(
    frame_botoes,
    text="Com IA",
    width=20,
    command=adicionar_tarefa_ia
).grid(row=0, column=1, padx=5, pady=5)

tk.Button(
    janela,
    text="Comparar agente vs não agente",
    command=comparar_agente
).pack(pady=10)

lista = tk.Listbox(janela, width=90, height=12)
lista.pack(pady=10)

frame_acoes = tk.Frame(janela)
frame_acoes.pack()

tk.Button(
    frame_acoes,
    text="Concluir",
    width=15,
    command=concluir_tarefa
).grid(row=0, column=0, padx=10)

tk.Button(
    frame_acoes,
    text="Remover",
    width=15,
    command=remover_tarefa
).grid(row=0, column=1, padx=10)

label_resultado = tk.Label(janela, text="", fg="blue")
label_resultado.pack(pady=10)

atualizar_lista()
janela.mainloop()
