# Gerenciador de Tarefas com IA

Projeto em Python com interface gráfica usando Tkinter, banco de dados SQLite e classificação de tarefas com IA pela API da Groq.

## Funcionalidades

- Cadastrar tarefa comum.
- Cadastrar tarefa com classificação por IA.
- Classificar categoria e prioridade automaticamente.
- Listar tarefas cadastradas.
- Marcar tarefa como concluída.
- Remover tarefa.
- Comparar sistema comum com agente de IA.
- Salvar tarefas localmente em SQLite.

## Tecnologias

- Python
- Tkinter
- SQLite
- Requests
- API da Groq

## Como executar

Instale as dependências:

```bash
pip install -r requirements.txt
```

Configure sua chave da Groq no terminal:

```bash
set GROQ_API_KEY=sua_chave_aqui
```

Execute o projeto:

```bash
python tarefas.py
```

## Observações

O arquivo `database.db` é criado automaticamente quando o programa roda.

O arquivo `configAPI.py` não deve ser enviado ao GitHub com chave real. Use variável de ambiente para proteger sua chave.
