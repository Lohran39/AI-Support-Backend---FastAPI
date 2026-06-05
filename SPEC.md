# AI Support Backend - FastAPI

## 1. Concept & Vision

Backend de atendimento automatizado com IA que recebe mensagens via webhook, classifica intenções internamente, salva conversas no MongoDB e retorna respostas estruturadas. O objetivo é demonstrar integração de APIs REST com banco de dados, classificação de texto baseada em regras, Docker Compose e boas práticas de desenvolvimento com FastAPI.

## 2. Technical Stack

- **Framework**: FastAPI (Python 3.11+)
- **Banco de Dados**: MongoDB
- **Containerização**: Docker + Docker Compose
- **Validação**: Pydantic
- **Testes**: pytest, pytest-asyncio
- **HTTP Client**: httpx

## 3. Project Structure

```
/ (workspace root)
├── Dockerfile
├── docker-compose.yml
├── JORNADA_DE_APRENDIZADO.md
├── SPEC.md
└── ai-support-backend-fastapi/
    ├── .env
    ├── requirements.txt
    ├── app/
    │   ├── __init__.py
    │   ├── config.py
    │   ├── main.py                   # FastAPI application entrypoint
    │   ├── database/
    │   │   ├── __init__.py
    │   │   └── mongo.py              # Conexão MongoDB
    │   ├── models/
    │   │   ├── __init__.py
    │   │   └── conversation.py       # Schemas Pydantic
    │   ├── routes/
    │   │   ├── __init__.py
    │   │   ├── health.py             # GET /health, GET /ready
    │   │   ├── webhooks.py           # POST /webhook/messages
    │   │   └── conversations.py      # GET /conversations, GET /conversations/{id}
    │   └── services/
    │       ├── __init__.py
    │       ├── classifier_service.py # Regras de classificação de intenção
    │       └── conversation_service.py # Lógica de conversas
    └── tests/
        ├── __init__.py
        ├── conftest.py
        ├── test_webhooks.py
        ├── test_conversations.py
        └── test_health.py
```

## 4. Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      External Sources                        │
│                   (Webhooks / Clients)                       │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
         ┌───────────────────────────────────────┐
         │        FastAPI Application            │
         │  (app/main.py - Lifespan Context)    │
         └────────────┬────────────────────────┘
                      │
         ┌────────────▼─────────────────┐
         │    Route Layer (Routes)      │
         │  ┌─────────────────────────┐ │
         │  │ Health Router           │ │
         │  │ ├─ GET /health          │ │
         │  │ └─ GET /ready           │ │
         │  ├─ Webhooks Router        │ │
         │  │ └─ POST /webhook/       │ │
         │  │    messages             │ │
         │  └─ Conversations Router   │ │
         │    ├─ GET /conversations   │ │
         │    └─ GET /conversations   │ │
         │       /{id}                │ │
         └────────────┬───────────────┘
                      │
         ┌────────────▼─────────────────────┐
         │    Service Layer (Services)      │
         │  ┌────────────────────────────┐  │
         │  │ Classifier Service         │  │
         │  │ - classify_intent()        │  │
         │  │   (keyword-based rules)    │  │
         │  ├─────────────────────────┤  │
         │  │ Conversation Service       │  │
         │  │ - create_conversation()    │  │
         │  │ - get_conversations()      │  │
         │  │ - get_conversation_by_id() │  │
         │  │ - generate_response()      │  │
         │  └────────────────────────────┘  │
         └────────────┬────────────────────┘
                      │
         ┌────────────▼───────────────────┐
         │    Database Layer (Database)   │
         │  ┌──────────────────────────┐  │
         │  │ MongoDB Connection       │  │
         │  │ (motor - async driver)   │  │
         │  └──────────────────────────┘  │
         └────────────┬──────────────────┘
                      │
                      ▼
              ┌────────────────┐
              │     MongoDB    │
              │  (conversations│
              │   collection)  │
              └────────────────┘
```

### Data Flow

**Webhook Message Flow:**
1. Client sends POST to `/webhook/messages` with `MessageInput` payload
2. Route handler receives and validates data via Pydantic schema
3. Service layer calls `classifier_service.classify_intent()` to extract intent
4. Service generates response template based on intent
5. Full conversation object created with UUID, timestamps, and status
6. Data persisted to MongoDB collection
7. Response returned to client with conversation metadata

**Retrieve Flow:**
1. Client requests GET `/conversations` or `/conversations/{id}`
2. Route handler passes parameters to service layer
3. Service queries MongoDB collection with skip/limit or ID filter
4. Results returned to client in paginated format

### Component Responsibilities

| Component | Responsibility |
|-----------|-----------------|
| **Routes** | HTTP request/response handling, parameter validation, error mapping |
| **Services** | Business logic, data orchestration, external calls |
| **Classifier** | Intent detection via keyword matching |
| **Database** | MongoDB connection lifecycle, query execution |
| **Models** | Pydantic schemas for request validation and type safety |

### Layers Overview

- **Presentation Layer (Routes)**: Handles HTTP concerns and request/response serialization
- **Business Logic Layer (Services)**: Implements domain logic and coordinates between components
- **Data Access Layer (Database)**: Manages MongoDB connection and CRUD operations
- **Domain Layer (Models)**: Defines data contracts and validation rules

## 5. Endpoints

### GET /
Retorna uma mensagem de boas-vindas para confirmar que a API está rodando.
- **Response**: `{"message": "AI Support Backend API está rodando!"}`

### GET /health
Verifica se a API está online.
- **Response**: `{"status": "healthy"}`

### GET /ready
Verifica se a API está pronta para receber tráfego.
- **Response**: `{"status": "ready"}`

### POST /webhook/messages
Recebe mensagens de fontes externas e cria uma conversa.
- **Body**:
  ```json
  {
    "name": "João",
    "phone": "5599999999999",
    "message": "Quero saber o preço do serviço"
  }
  ```
- **Response**:
  ```json
  {
    "conversation_id": "abc123",
    "name": "João",
    "phone": "5599999999999",
    "message": "Quero saber o preço do serviço",
    "intent": "comercial",
    "status": "received",
    "suggested_response": "Olá João, vou te ajudar com informações comerciais!",
    "created_at": "2026-06-02T12:00:00Z",
    "updated_at": "2026-06-02T12:00:00Z"
  }
  ```

### GET /conversations
Lista conversas com paginação.
- **Query params**: `skip` (default 0), `limit` (default 20)
- **Response**:
  ```json
  {
    "conversations": [/* lista de conversas */],
    "skip": 0,
    "limit": 20
  }
  ```

### GET /conversations/{conversation_id}
Busca conversa específica por ID.
- **Response**: objeto de conversa completo ou `404` se não encontrado.

> Observação: o endpoint `/classify` não está exposto publicamente. A classificação é realizada internamente quando uma mensagem chega em `/webhook/messages`.

## 6. Data Model

### Conversation (MongoDB Collection)
```json
{
  "conversation_id": "uuid",
  "name": "string",
  "phone": "string",
  "message": "string",
  "intent": "string",
  "status": "received",
  "suggested_response": "string",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

> Nota: o MongoDB grava internamente um campo `_id`, mas o objeto retornado pela API não inclui `_id`.

## 7. Intent Classification

Classificação por regras simples com palavras-chave:
- **comercial**: preço, custo, valor, orçamento, contratar, plano
- **suporte**: erro, problema, bug, não funciona, ajuda
- **satisfacao**: obrigado, excelente, ótimo, elogio
- **cancelamento**: cancelar, devolver, reembolso
- **outro**: caso nenhum termo corresponda

## 8. Error Handling

- 400 Bad Request: payload inválido
- 404 Not Found: recurso não encontrado
- 422 Unprocessable Entity: validação falhou
- 500 Internal Server Error: erro inesperado

## 9. Environment Variables

O arquivo `.env` em `ai-support-backend-fastapi/` contém as variáveis de ambiente usadas pelo projeto:

```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=ai_support
API_HOST=0.0.0.0
API_PORT=8000
```

## 10. How to Run

```bash
# Com Docker
docker compose up --build

# Sem Docker
cd ai-support-backend-fastapi
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 11. Semantic Commits

```
feat: create project structure and base configuration
feat: implement MongoDB connection
feat: add conversation model and service
feat: create webhook endpoint for messages
feat: implement intent classification service
feat: add conversations listing endpoints
feat: implement error handling middleware
docs: update README with API documentation
test: add pytest configuration and basic tests
fix: handle empty message payload edge case
chore: add Docker Compose configuration
```
