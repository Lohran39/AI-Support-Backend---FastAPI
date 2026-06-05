# 🤖 AI Support Backend - FastAPI

Backend de atendimento automatizado com IA que recebe mensagens via webhook, classifica intenções, salva conversas no MongoDB e retorna respostas estruturadas.

## 📋 Índice

- [Características](#características)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Como Rodar](#como-rodar)
- [Endpoints da API](#endpoints-da-api)
- [Exemplos de Uso](#exemplos-de-uso)
- [MongoDB Compass](#mongodb-compass)
- [Logs Estruturados](#logs-estruturados)
- [Testes](#testes)
- [Arquitetura](#arquitetura)

---

## ✨ Características

✅ **API REST** com FastAPI  
✅ **Classificação de Intenção** baseada em palavras-chave  
✅ **MongoDB** para persistência de dados  
✅ **Docker Compose** para ambiente isolado  
✅ **Logs Estruturados** com Structlog (JSON)  
✅ **Testes Automatizados** com Pytest  
✅ **Swagger/OpenAPI** automático  

---

## 📦 Requisitos

- **Docker** e **Docker Compose**
- (Opcional) MongoDB Compass
- (Opcional) Postman ou Insomnia para testar API

---

## 🚀 Instalação

### 1. Clone ou acesse o projeto

```bash
cd "Atendimento Automatizado com IA"
```

### 2. Estrutura de arquivos

```
ai-support-backend-fastapi/
├── app/
│   ├── main.py                      # Aplicação FastAPI
│   ├── config.py                    # Variáveis de ambiente
│   ├── logging_config.py            # Configuração de logs
│   ├── database/
│   │   └── mongo.py                 # Conexão MongoDB
│   ├── models/
│   │   └── conversation.py          # Schemas Pydantic
│   ├── routes/
│   │   ├── health.py                # Health checks
│   │   ├── webhooks.py              # Receber mensagens
│   │   └── conversations.py         # Listar conversas
│   └── services/
│       ├── classifier_service.py    # Classificar intenção
│       └── conversation_service.py  # Lógica de conversas
├── tests/
│   ├── test_webhooks.py
│   ├── test_conversations.py
│   └── test_health.py
├── requirements.txt                 # Dependências Python
├── .env                            # Variáveis de ambiente
└── Dockerfile
```

---

## 🐳 Como Rodar

### Opção 1: Com Docker (Recomendado)

```bash
# Iniciar containers
docker compose up -d

# Verificar se está rodando
docker compose ps

# Ver logs em tempo real
docker compose logs api -f
```

A API estará disponível em: **http://localhost:8000**

Swagger automático em: **http://localhost:8000/docs**

### Opção 2: Sem Docker (local)

```bash
# Instalar dependências
cd ai-support-backend-fastapi
pip install -r requirements.txt

# Iniciar MongoDB localmente (ou mudar MONGODB_URL no .env)
# Iniciar a API
uvicorn app.main:app --reload

# Testes
pytest tests/ -v
```

---

## 🔌 Endpoints da API

### 1. GET `/`
Confirma que a API está rodando.

**Response:**
```json
{
  "message": "AI Support Backend API está rodando!"
}
```

### 2. GET `/health`
Health check simples.

**Response:**
```json
{
  "status": "healthy"
}
```

### 3. GET `/ready`
Verifica se está pronto para tráfego.

**Response:**
```json
{
  "status": "ready"
}
```

### 4. POST `/webhook/messages`
Recebe uma mensagem e cria uma conversa.

**Body:**
```json
{
  "name": "João Silva",
  "phone": "5585999999999",
  "message": "Quero saber o preço do seu serviço",
  "timestamp": "2026-06-03T15:30:00Z"
}
```

**Response (201):**
```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "João Silva",
  "phone": "5585999999999",
  "message": "Quero saber o preço do seu serviço",
  "intent": "comercial",
  "status": "received",
  "suggested_response": "Olá João Silva! Vou te ajudar com informações comerciais.",
  "timestamp": "2026-06-03T15:30:00Z",
  "created_at": "2026-06-03T15:30:45.123456Z",
  "updated_at": "2026-06-03T15:30:45.123456Z"
}
```

### 5. GET `/conversations`
Lista todas as conversas com paginação.

**Query Params:**
- `skip` (default: 0) - Pular N registros
- `limit` (default: 20, max: 100) - Limitar resultados

**Example:**
```
GET /conversations?skip=0&limit=10
```

**Response:**
```json
{
  "conversations": [
    {
      "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "João Silva",
      "phone": "5585999999999",
      "message": "Quero saber o preço do seu serviço",
      "intent": "comercial",
      "status": "received",
      "suggested_response": "Olá João Silva! Vou te ajudar com informações comerciais.",
      "created_at": "2026-06-03T15:30:45.123456Z",
      "updated_at": "2026-06-03T15:30:45.123456Z"
    }
  ],
  "skip": 0,
  "limit": 10
}
```

### 6. GET `/conversations/{conversation_id}`
Busca uma conversa específica.

**Example:**
```
GET /conversations/550e8400-e29b-41d4-a716-446655440000
```

**Response (200):**
```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "João Silva",
  "phone": "5585999999999",
  "message": "Quero saber o preço do seu serviço",
  "intent": "comercial",
  "status": "received",
  "suggested_response": "Olá João Silva! Vou te ajudar com informações comerciais.",
  "created_at": "2026-06-03T15:30:45.123456Z",
  "updated_at": "2026-06-03T15:30:45.123456Z"
}
```

**Response (404) - Não encontrado:**
```json
{
  "detail": "Conversation not found"
}
```

---

## 📝 Exemplos de Uso

### Com cURL

```bash
# Enviar mensagem
curl -X POST http://localhost:8000/webhook/messages \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Maria",
    "phone": "5585988888888",
    "message": "Tive um erro ao usar o sistema"
  }'

# Listar conversas
curl http://localhost:8000/conversations

# Buscar conversa específica
curl http://localhost:8000/conversations/550e8400-e29b-41d4-a716-446655440000
```

### Com Python

```python
import requests

# Enviar mensagem
response = requests.post(
    "http://localhost:8000/webhook/messages",
    json={
        "name": "Carlos",
        "phone": "5585987654321",
        "message": "Quero cancelar meu plano"
    }
)
print(response.json())

# Listar conversas
response = requests.get("http://localhost:8000/conversations?limit=5")
print(response.json())
```

### Com JavaScript/Fetch

```javascript
// Enviar mensagem
fetch('http://localhost:8000/webhook/messages', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: 'Ana',
    phone: '5585986666666',
    message: 'Obrigada pelo excelente atendimento!'
  })
})
.then(r => r.json())
.then(data => console.log(data))
```

---

## 🗄️ MongoDB Compass

Visualize os dados em tempo real:

### Passos:

1. **Abra MongoDB Compass** (baixe em https://www.mongodb.com/try/download/compass)

2. **Conexão rápida:**
   - String: `mongodb://localhost:27017`
   - Clique em "Connect"

3. **Navegue para:**
   - Database: `ai_support`
   - Collection: `conversations`

4. **Veja os dados sendo salvos em tempo real!** 📊

---

## 📊 Logs Estruturados

Os logs são estruturados em **JSON** para fácil análise:

### Ver logs em tempo real:

```bash
docker compose logs api -f
```

### Exemplos de logs:

**Startup:**
```json
{"event": "application_startup", "timestamp": "2026-06-03T22:40:30.545489Z"}
{"event": "mongodb_connected", "timestamp": "2026-06-03T22:40:30.562543Z"}
```

**Webhook recebido:**
```json
{"event": "webhook_received", "name": "João", "phone": "5599999", "message_length": 45, "timestamp": "2026-06-03T22:41:15Z"}
```

**Intenção classificada:**
```json
{"event": "intent_classified", "intent": "comercial", "confidence": 0.9, "timestamp": "2026-06-03T22:41:15Z"}
```

**Conversa salva:**
```json
{"event": "conversation_saved", "conversation_id": "abc123", "intent": "comercial", "timestamp": "2026-06-03T22:41:16Z"}
```

### Filtrar logs:

```bash
# Ver só webhook_received
docker compose logs api | grep "webhook_received"

# Ver só erros
docker compose logs api | grep "error"

# Ver só conversas salvas
docker compose logs api | grep "conversation_saved"
```

---

## 🧪 Testes

### Rodar todos os testes:

```bash
docker compose exec api pytest tests/ -v
```

### Rodar testes específicos:

```bash
# Testes de webhook
docker compose exec api pytest tests/test_webhooks.py -v

# Testes de conversas
docker compose exec api pytest tests/test_conversations.py -v

# Testes de health
docker compose exec api pytest tests/test_health.py -v
```

### Teste específico:

```bash
docker compose exec api pytest tests/test_webhooks.py::test_receive_message_success -v
```

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────┐
│      Cliente Externo/Webhook        │
└──────────────┬──────────────────────┘
               │
               ▼
         ┌──────────────┐
         │ FastAPI App  │
         └──────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
    ▼                     ▼
┌─────────┐        ┌──────────────┐
│ Routes  │        │ Services     │
└─────────┘        └──────────────┘
                          │
                  ┌───────┴────────┐
                  │                │
                  ▼                ▼
          ┌──────────────┐  ┌─────────────┐
          │ Classifier   │  │ Conversation│
          └──────────────┘  └─────────────┘
                  │                │
                  └────────┬───────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Database Layer   │
                  │  (MongoDB)       │
                  └──────────────────┘
```

### Camadas:

- **Routes**: Tratam requisições HTTP
- **Services**: Lógica de negócio
- **Classifier**: Detecta intenção
- **Database**: Persiste dados

---

## 🔄 Classificação de Intenção

Baseada em palavras-chave:

| Intenção | Palavras-chave |
|----------|---|
| **comercial** | preço, custo, valor, orçamento, contratar, plano |
| **suporte** | erro, problema, bug, não funciona, ajuda |
| **satisfação** | obrigado, excelente, ótimo, elogio |
| **cancelamento** | cancelar, devolver, reembolso |
| **outro** | (default - sem match) |

---

## 🌍 Variáveis de Ambiente

Arquivo `.env`:

```env
# URL do MongoDB
# Local: mongodb://localhost:27017
# Docker: mongodb://mongo:27017
MONGODB_URL=mongodb://localhost:27017

# Nome do banco de dados
DATABASE_NAME=ai_support

# Configuração da API
API_HOST=0.0.0.0
API_PORT=8000
```

---

## 🛑 Parar os Containers

```bash
docker compose down
```

---

## 📞 Suporte

Se encontrar problemas:

1. Verifique os logs: `docker compose logs api -f`
2. Confirme que MongoDB está rodando: `docker compose ps`
3. Teste um endpoint: `curl http://localhost:8000/health`


---

## 📄 Licença

Open Source - Use livremente! 🚀

---

**Desenvolvido com ❤️ em FastAPI + MongoDB**
# AI-Support-Backend---FastAPI
