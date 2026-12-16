# Task API

Uma API simples para gerenciamento de tarefas, desenvolvida com Python, FastAPI e SQLite.

## Tecnologias

- Python
- FastAPI
- SQLite

## Como executar

1. Clone o repositório:

   ```bash
   git clone https://github.com/Thiago3011/task-api.git
   cd task-api
   ```

2. (Opcional, mas recomendado) Crie e ative um ambiente virtual:

   ```bash
   python -m venv .venv
   ```

   No Windows:

   ```bash
   .venv\\Scripts\\activate
   ```

   No Linux ou macOS:

   ```bash
   source .venv/bin/activate
   ```

3. Instale as dependências e inicie a API:

   ```bash
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

A API ficará disponível em http://127.0.0.1:8000. A documentação interativa do FastAPI fica em http://127.0.0.1:8000/docs.

O arquivo `tasks.db` e a tabela `tasks` são criados automaticamente na primeira inicialização.

## Endpoints

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/` | Mensagem inicial |
| GET | `/health` | Verifica a API e a conexão com o banco |
| POST | `/tasks` | Cria uma tarefa |
| GET | `/tasks` | Lista tarefas |
| GET | `/tasks/stats` | Retorna o total de tarefas, concluídas e pendentes |
| GET | `/tasks/{task_id}` | Consulta uma tarefa |
| PUT | `/tasks/{task_id}` | Atualiza título e descrição |
| PATCH | `/tasks/{task_id}/completion` | Atualiza o status de conclusão |
| DELETE | `/tasks/{task_id}` | Exclui uma tarefa |

## Estatísticas

O endpoint `GET /tasks/stats` retorna a quantidade total de tarefas, quantas foram concluídas e quantas ainda estão pendentes. Não exige parâmetros.

Exemplo de resposta:

```json
{
  "total": 10,
  "completed": 4,
  "pending": 6
}
```

## Filtros e paginação

A listagem aceita os seguintes parâmetros opcionais:

- `completed=true` ou `completed=false`: filtra pelo status.
- `search=texto`: procura parte do texto no título; espaços extras no início e no fim são ignorados, e um valor composto apenas por espaços não aplica o filtro.
- `limit=20`: quantidade de registros por página (de 1 a 100).
- `offset=0`: quantidade de registros a ignorar.

Exemplo:

```http
GET /tasks?completed=false&search=estudar&limit=10&offset=0
```

## Exemplo de criação

Envie uma requisição `POST /tasks` com o corpo:

```json
{
  "title": "Estudar FastAPI",
  "description": "Praticar criação de endpoints"
}
```

O campo `title` é obrigatório (de 1 a 100 caracteres). O campo `description` é opcional (até 500 caracteres).

## Banco de dados

A aplicação utiliza SQLite e cria o banco local `tasks.db` automaticamente. Esse arquivo é ignorado pelo Git para que os dados locais não sejam enviados ao repositório.

## Status

Projeto em desenvolvimento para praticar os fundamentos de APIs com Python, FastAPI e SQL.
