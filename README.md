# Todo Events API

API REST para gerenciamento de eventos usando FastAPI, SQLModel e Alembic.

## 🚀 Instalação

1. **Criar ambiente virtual:**
```bash
python -m venv venv
```

2. **Ativar ambiente virtual:**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instalar dependências:**
```bash
pip install -r requirements.txt
```

4. **Configurar variáveis de ambiente:**
```bash
copy env.example .env
```

## 🗄️ Primeira Migration (Base)

1. **Gerar migration inicial:**
```bash
alembic revision --autogenerate -m "base schema"
```

2. **Aplicar migration:**
```bash
alembic upgrade head
```

## 🏃‍♂️ Rodar a API

```bash
uvicorn app.main:app --reload
```

**URLs disponíveis:**
- **Swagger UI:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/healthz
- **API Base:** http://localhost:8000/events

## 📊 Evoluir Schema sem Perder Dados

1. **Editar modelos** (ex: adicionar nova coluna em `app/models/event.py`):
```python
# Exemplo: adicionar campo opcional
priority: Optional[str] = Field(default=None, index=True)
```

2. **Gerar nova migration:**
```bash
alembic revision --autogenerate -m "add priority field"
```

3. **Aplicar migration:**
```bash
alembic upgrade head
```

## 🐘 Trocar para PostgreSQL

1. **Instalar driver PostgreSQL:**
```bash
pip install psycopg
```

2. **Configurar DATABASE_URL no .env:**
```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/dbname
```

3. **Executar migrations:**
```bash
alembic upgrade head
```

## 📝 Endpoints da API

### Eventos

- **POST** `/events` - Criar evento
- **GET** `/events` - Listar eventos (com filtros)
- **GET** `/events/{id}` - Obter evento por ID
- **PUT** `/events/{id}` - Atualizar evento
- **DELETE** `/events/{id}` - Excluir evento

### Filtros de Listagem

- `status` - Filtrar por status
- `date_from` - Data inicial
- `date_to` - Data final  
- `q` - Busca em título e descrição

### Exemplo de Uso

```bash
# Criar evento
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Reunião de Equipe",
    "description": "Discussão sobre próximos projetos",
    "address_text": "Rua das Flores, 123",
    "start_at": "2024-01-15T14:00:00"
  }'

# Listar eventos
curl "http://localhost:8000/events?status=todo"

# Buscar eventos
curl "http://localhost:8000/events?q=reunião"
```

## 🔧 Comandos Alembic Úteis

```bash
# Ver histórico de migrations
alembic history

# Ver migration atual
alembic current

# Fazer downgrade
alembic downgrade -1

# Aplicar migration específica
alembic upgrade <revision_id>
```

## 📋 Notas sobre SQLite

- **WAL Mode:** Habilitado automaticamente para melhor performance de leitura concorrente
- **Produção:** Para alta concorrência, considere migrar para PostgreSQL
- **Backup:** SQLite é um arquivo único (`data.db`) - fácil de fazer backup

## 🏗️ Estrutura do Projeto

```
.
├── app/
│   ├── core/
│   │   ├── config.py      # Configurações
│   │   └── db.py          # Conexão com banco
│   ├── models/
│   │   └── event.py       # Modelo Event
│   ├── schemas/
│   │   └── event.py       # Schemas Pydantic
│   ├── routers/
│   │   └── events.py      # Rotas CRUD
│   └── main.py            # App FastAPI
├── alembic/
│   ├── env.py             # Configuração Alembic
│   └── versions/          # Migrations
├── requirements.txt
├── alembic.ini
└── README.md
```

## 🧪 Testando a API

1. Acesse http://localhost:8000/docs
2. Teste os endpoints diretamente na interface Swagger
3. Verifique se as operações CRUD funcionam corretamente
4. Teste os filtros de busca e ordenação
