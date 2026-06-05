# AI Support Backend - Diário de Aprendizado

Este arquivo documenta todo o processo de construção do projeto, passo a passo, com explicações detalhadas de cada conceito aprendido.

---

## Índice

1. [Estrutura do Projeto](#1-estrutura-do-projeto)
2. [Requirements.txt - Dependências](#2-requirementstxt---dependências)
3. [app/config.py - Configurações e Variáveis de Ambiente](#3-appconfigpy---configurações-e-variáveis-de-ambiente)
4. [app/database/mongo.py - Conexão com MongoDB](#4-appdatabasemongopy---conexão-com-mongodb)
5. [app/models/conversation.py - Modelos Pydantic](#5-appmodelsconversationpy---modelos-pydantic)
6. [app/services/classifier_service.py - Serviço de Classificação](#6-appservicesclassifier_servicepy---serviço-de-classificação)
7. [app/services/conversation_service.py - Serviço de Conversas](#7-appservicesconversation_servicepy---serviço-de-conversas)
8. [app/routes - Endpoints da API](#8-approutes---endpoints-da-api)
9. [app/main.py - Ponto de Entrada](#9-appmainpy---ponto-de-entrada)
10. [app/utils/errors.py - Tratamento de Erros](#10-apputilserrorspy---tratamento-de-erros)
11. [Docker e docker-compose.yml](#11-docker-e-docker-composeyml)
12. [README.md - Documentação do Projeto](#12-readmemd---documentação-do-projeto)
13. [Testes com pytest](#13-testes-com-pytest)
14. [Logs Estruturados com Structlog](#14-logs-estruturados-com-structlog)

---

## 1. Estrutura do Projeto

### Por que organizar em pastas?

Em Python, separar o código em pastas (módulos) é essencial para:

- **Manutenção**: É mais fácil encontrar onde algo está
- **Testes**: Você pode testar partes isoladas do código
- **Reutilização**: Um serviço pode ser usado em diferentes lugares
- **Escalabilidade**: Quando o projeto cresce, já está organizado

### Estrutura criada:

```
ai-support-backend-fastapi/
├── app/
│   ├── __init__.py          # Marca "app" como um package Python
│   ├── main.py              # Entry point - ponto de entrada da aplicação
│   ├── config.py            # Configurações centralizadas
│   ├── routes/               # Endpoints da API (rotas)
│   ├── services/             # Lógica de negócio
│   ├── models/               # Schemas de dados (Pydantic)
│   ├── database/             # Conexão com banco de dados
│   └── utils/                # Funções auxiliares
└── tests/                    # Testes automatizados
```

### O que é `__init__.py`?

O arquivo `__init__.py` marca uma pasta como um **package** Python. Sem ele, Python não consegue importar módulos daquela pasta.

```bash
touch app/__init__.py
touch app/routes/__init__.py
# ... etc para cada pasta
```

---

## 2. Requirements.txt - Dependências

### O que são dependências?

Dependências são bibliotecas externas que seu projeto precisa para funcionar. O `requirements.txt` lista todas elas para que outra pessoa possa instalar com um comando.

### Arquivo criado:

```
fastapi==0.115.0
uvicorn[standard]==0.30.6
pydantic==2.9.2
pydantic-settings==2.5.2
motor==3.5.1
python-dotenv==1.0.1
httpx==0.27.2
pytest==8.3.3
pytest-asyncio==0.24.0
```

### Explicação de cada dependência (para Iniciantes):

| Biblioteca | Para quê? | Analogia |
|-----------|-----------|----------|
| **FastAPI** | "Esqueleto" da aplicação. Define rotas e fica escutando requisições | Garçom que recebe pedidos e entrega respostas |
| **Uvicorn** | "Motor" que ligatudo. Sem ele, FastAPI nãoconsegue rodar | Tomada que dá energia para o garçom trabalhar |
| **Pydantic** | Valida os dados automaticamente. Se alguém mandar texto onde espera número, уже rejeita | Segurança da porta que confere se os dados estão no formato certo |
| **Pydantic-settings** | Lê configurações do sistema (variáveis de ambiente) | Cofre que guarda senhas e configurações |
| **Motor** | "Tradutor" entre Python e MongoDB. É async (não trava esperando o banco) | Motor de combustível que não para enquanto espera |
| **Python-dotenv** | Lê o arquivo `.env` onde ficam configurações sensíveis | Empregado que abre o cofre e coloca as notas na mesa |
| **HTTPX** | Permite consumir outras APIs externas | Carteiro que busca informações em outros lugares |
| **Pytest** | Escrever e rodar testes automatizados | Instrutor que verifica se você aprendeu corretamente |
| **Pytest-asyncio** | Permite testar funções async com pytest | Plugin que ensina o instrutor a verificar código assíncrono |

### Como instalar:

```bash
pip install -r requirements.txt
```

---

## 3. app/config.py - Configurações e Variáveis de Ambiente

### O que são variáveis de ambiente?

Imagine que você tem um **cofre** com gavetas etiquetadas. Cada gaveta guarda uma configuração do sistema:

```
┌─────────────────────────────────────────────┐
│  COFRE DE CONFIGURAÇÕES                     │
├─────────────────────────────────────────────┤
│  [MONGODB_URL]     → mongodb://localhost    │
│  [DATABASE_NAME]   → ai_support            │
│  [API_PORT]        → 8000                  │
└─────────────────────────────────────────────┘
```

Elas existem **fora do código** e são usadas para configurações que mudam entre ambientes.

Exemplo: No seu computador (desenvolvimento) a porta é 8000. No servidor (produção) pode ser 80.

### O que é um arquivo `.env`?

É um arquivo de texto onde você guarda essas configurações de forma segura:

```bash
# arquivo .env (NUNCA commitar no Git!)
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=ai_support
API_PORT=8000
API_KEY=minha_chave_secreta
```

### Duas ferramentas diferentes para coisas diferentes

São duas bibliotecas com propósitos distintos:

| Biblioteca | O que faz | Analogia |
|-----------|-----------|----------|
| `python-dotenv` | Lê o `.env` e coloca no ambiente do sistema | O **empregado** que abre o cofre e coloca as notas na mesa |
| `pydantic-settings` | Lê as variáveis DO ambiente e **valida** os tipos | O **contador** que confere se cada valor está no formato certo |

### Sem nenhuma biblioteca (manual):

```python
import os

# Você mesmo teria que pegar do ambiente
mongodb_url = os.environ.get("MONGODB_URL", "mongodb://localhost:27017")
port = int(os.environ.get("API_PORT", "8000"))  # Tem que converter manualmente!
```

### Com python-dotenv:

```python
from dotenv import load_dotenv
import os

load_dotenv()  # Lê o arquivo .env e coloca no ambiente

mongodb_url = os.environ.get("MONGODB_URL")
port = os.environ.get("API_PORT")
# Problema: se escreverem "abc" em API_PORT, você só descobre tarde demais
```

### Com pydantic-settings:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    api_port: int = 8000

settings = Settings()
print(settings.api_port)  # Se .env tiver "abc", dá ERRO NA HORA
```

### O que o pydantic-settings faz por baixo dos panos:

1. Procura variáveis no ambiente (`.env` ou sistema operacional)
2. Verifica se o **tipo** está correto (str, int, float, bool)
3. Se o tipo estiver errado → **erro imediatamente** (fail fast)
4. Se a variável não existir → usa o **valor padrão**

### Exemplo prático de validação:

```python
class Settings(BaseSettings):
    api_port: int = 8000  # Esperando um número inteiro

# No seu .env você escreve (por engano):
# API_PORT=abc

# Ao iniciar a aplicação, você recebe:
# ValidationError: api_port must be an integer
```

Sem o Pydantic, esse erro só apareceria quando o código tentasse usar `port` como número.

### Pydantic funciona com código sync ou async?

**Sim!** Pydantic é independente de async/sync. Ele só faz **validação de dados**.

```python
from pydantic import BaseModel

class Usuario(BaseModel):
    nome: str
    idade: int

# Pode usar em função SYNC
def criar_usuario_sync(dados: Usuario):
    return dados

# Pode usar em função ASYNC
async def criar_usuario_async(dados: Usuario):
    return dados
```

Pydantic = Validação de dados (funciona em qualquer lugar)
async/await = Execução não-bloqueante (para I/O)

Os dois são **independentes** e se complementam.

### Código criado:

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "ai_support"
    api_host: str = "0.0.0.0"
    api_port: int = 8000


settings = Settings()
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| Variável de ambiente | Configuração guardada fora do código |
| `.env` | Arquivo que guarda variáveis de ambiente localmente |
| `python-dotenv` | Biblioteca que lê o arquivo `.env` |
| `pydantic-settings` | Biblioteca que lê variáveis E valida tipos |
| `BaseSettings` | Classe base que oferece validação automática |
| Validação de tipos | Garante que o valor é do tipo esperado |
| Fail fast | Erro imediato se algo estiver errado |

---

## 4. app/database/mongo.py - Conexão com MongoDB

### Conceito: Motor (Driver Async do MongoDB)

**Motor** é o driver assíncrono do MongoDB para Python.

| Driver | Bloqueante? | Uso |
|--------|-------------|-----|
| `pymongo` | Sim (bloqueia) | Scripts simples |
| `motor` | Não (async) | APIs e aplicações web |

### Por que usar async?

Se você usa driver **bloqueante**:
```python
# Thread fica parado esperando o banco (não recomendada para APIs)
resultado = db.collection.find_one({"id": 1})
proxima_funcao()  # Só executa DEPOIS que find_one() terminar
```

Se você usa driver **assíncrono**:
```python
# Thread pode processar outras requisições enquanto espera
resultado = await db.collection.find_one({"id": 1})
proxima_funcao()  # Executa logo em seguida (não espera)
```

### Quando usar async/await?

| Situação | Usar |
|---------|------|
| Operações de banco de dados | `async` |
| Requisições HTTP (APIs externas) | `async` |
| Operações de arquivo | `async` |
| Cálculos matemáticos | `sync` (normal) |
| Validação de dados | `sync` (normal) |

### Código criado:

```python
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = None
db = None


async def connect_to_mongo():
    global client, db
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.database_name]


async def close_mongo_connection():
    global client
    if client:
        client.close()
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `from motor.motor_asyncio import AsyncIOMotorClient` | Importa cliente async do MongoDB |
| `async def` | Define função assíncrona (pode usar `await`) |
| `await` | Espera resultado de operação I/O sem bloquear |
| `global client, db` | Indica que vamos modificar variáveis globais |
| `client.close()` | Fecha conexão e libera recursos |

### Como usar no projeto:

```python
from app.database.mongo import db

# Encontrar um documento
resultado = await db.conversations.find_one({"conversation_id": "123"})

# Inserir a documento
await db.conversations.insert_one({"mensagem": "Olá"})
```

---

## 5. app/models/conversation.py - Modelos Pydantic

### Conceito: O que é Pydantic?

Pydantic é uma biblioteca de **validação de dados**. Ele define "schemas" (esquemas) que os dados devem seguir.

### Por que usar?

Sem Pydantic:
```python
# Você receberia um dicionário e precisaria validar manualmente
dados = request.json()
if not dados.get("name"):
    raise ValueError("name é obrigatório")
if not isinstance(dados.get("phone"), str):
    raise ValueError("phone deve ser string")
```

Com Pydantic:
```python
# Pydantic valida automaticamente
class Mensagem(BaseModel):
    name: str
    phone: str

mensagem = Mensagem(**request.json())  # raise se dados inválidos
```

### Conceito: O que são metadados?

**Metadados = dados sobre dados**

É informação que **descreve** outra informação.

#### Exemplos do dia a dia:

| Dado | Metadado |
|------|----------|
| Foto no celular | Data que foi tirada, tamanho, localização |
| Música no Spotify | Artista, álbum, duração, gênero |
| Livro | Autor, editora, número de páginas, ISBN |
| E-mail | Remetente, assunto, data de envio |

A **foto** é o dado. A **data, tamanho, localização** são metadados (descrevem a foto).

#### No nosso código:

```python
name: str = Field(..., min_length=1, description="Nome do cliente")
```

| Parte | É... | Descrição |
|-------|------|-----------|
| `name: str` | o **dado** | O nome em si |
| `min_length=1` | **metadado** | Regra de validação |
| `description="Nome do cliente"` | **metadado** | Descrição para o Swagger |

O Pydantic usa esses metadados para:
1. **Validar** se o dado está correto (`min_length=1`)
2. **Documentar** automaticamente no Swagger (`description`)

### Código criado (modelo MessageInput):

```python
from pydantic import BaseModel, Field
from datetime import datetime


class MessageInput(BaseModel):
    name: str = Field(..., min_length=1, description="Nome do cliente")
    phone: str = Field(..., min_length=1, description="Telefone do cliente")
    message: str = Field(..., min_length=1, description="Mensagem do cliente")
```

### Código criado (modelo ConversationResponse):

```python
class ConversationResponse(BaseModel):
    conversation_id: str
    intent: str
    status: str
    suggested_response: str
    created_at: datetime
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `class Foo(BaseModel)` | Cria um schema Pydantic que valida dados |
| `Field(...)` | Define metadados do campo (descrição, validação) |
| `...` (ellipsis) | Campo é **obrigatório** |
| `min_length=1` | Mínimo de 1 caractere |
| `description` | Descrição que aparece no Swagger |
| **metadados** | Dados que descrevem outros dados |

---

## 6. app/services/classifier_service.py - Serviço de Classificação

### Conceito: O que é um Service?

**Service** (serviço) é uma camada de lógica de negócio. Ela fica entre os **routes** (endpoints) e o **database**.

```
┌─────────────────────────────────────────────────────────────┐
│                      API Request                            │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  Route (endpoint)  - Recebe a requisição                    │
│  Ex: @router.post("/messages")                              │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  Service (lógica) - Processa os dados, aplica regras        │
│  Ex: classify_intent(), create_conversation()               │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  Database (salvar) - Persiste no banco                      │
│  Ex: db.conversations.insert_one()                          │
└─────────────────────────────────────────────────────────────┘
```

### Por que separar em camadas?

| Benefício | Explicação |
|-----------|------------|
| **Testes** | Você testa o service isolado, sem precisar de endpoints |
| **Reutilização** | O mesmo service pode ser usado em diferentes endpoints |
| **Organização** | Cada arquivo tem uma responsabilidade clara |
| **Manutenção** | Mudar lógica não afeta os endpoints |

### Conceito: Dicionário em Python

Dicionário é uma estrutura de dados que armazena pares de **chave-valor**.

```python
# Criar dicionário
pessoa = {
    "nome": "João",
    "idade": 30,
    "cidade": "São Paulo"
}

# Acessar valor pela chave
print(pessoa["nome"])  # Saída: "João"

# Acessar com .get() (mais seguro)
print(pessoa.get("nome"))  # Saída: "João"
print(pessoa.get("profissão", "Não informado"))  # Saída: "Não informado"
```

### Conceito: Iterar sobre dicionário

```python
# items() retorna pares de chave-valor
for chave, valor in pessoa.items():
    print(f"{chave}: {valor}")

# Saída:
# nome: João
# idade: 30
# cidade: São Paulo
```

### Conceito: Laço for (loop)

O `for` repete código para cada item de uma sequência.

```python
# Para cada número na lista, imprime o dobro
numeros = [1, 2, 3, 4]
for numero in numeros:
    print(numero * 2)

# Saída:
# 2
# 4
# 6
# 8
```

### Conceito: Operador `in` (membership test)

Verifica se um item está dentro de uma sequência.

```python
# Com string
mensagem = "Quero saber o preço do serviço"
print("preço" in mensagem)  # Saída: True

# Com lista
frutas = ["maçã", "banana", "uva"]
print("banana" in frutas)  # Saída: True
print("abacaxi" in frutas)  # Saída: False
```

### Conceito: Operador `-> dict` (type hint)

Type hints indicam o tipo esperado de uma variável ou retorno.

```python
def classify_intent(message: str) -> dict:
    # message deve ser str
    # essa função deve retornar dict
    return {"intent": "comercial", "confidence": 0.9}
```

### Código criado:

```python
# Dicionário global com intenções e palavras-chave
INTENTS = {
    "comercial": ["preço", "custo", "valor", "orçamento", "contratar", "plano"],
    "suporte": ["erro", "problema", "bug", "não funciona", "ajuda"],
    "satisfacao": ["obrigado", "excelente", "ótimo", "elogio"],
    "cancelamento": ["cancelar", "devolver", "reembolso"],
}


def classify_intent(message: str) -> dict:
    """
    Classifica a intenção de uma mensagem baseado em palavras-chave.

    Args:
        message: O texto da mensagem do cliente

    Returns:
        Dicionário com 'intent' e 'confidence'
    """
    # Converte mensagem para minúsculas (case insensitive)
    message_lower = message.lower()

    # Para cada intenção e suas palavras-chave
    for intent, keywords in INTENTS.items():
        for keyword in keywords:
            # Se alguma palavra-chave estiver na mensagem
            if keyword in message_lower:
                return {
                    "intent": intent,
                    "confidence": 0.9  # 90% de confiança
                }

    # Se nenhuma palavra-chave for encontrada
    return {
        "intent": "outro",
        "confidence": 0.5  # 50% de confiança (incerteza)
    }
```

### Fluxo de execução:

```
Entrada: "Quero saber o preço do serviço"

1. message_lower = "quero saber o preço do serviço"
2. for intent="comercial", keywords=["preço", "custo", ...]
   for keyword="preço"
   if "preço" in "quero saber o preço do serviço" → True!
3. return {"intent": "comercial", "confidence": 0.9}
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `dict = {}` | Cria dicionário com pares chave-valor |
| `dict.items()` | Retorna pares (chave, valor) para iterar |
| `for chave, valor in dict.items()` | Iterar sobre dicionário |
| `if x in y` | Verifica se x está contido em y |
| `str.lower()` | Converte string para minúsculas |
| `-> dict` | Type hint: essa função retorna dict |
| `return` | Retorna um valor da função |
| `service` | Camada de lógica entre route e database |

---

## 7. app/services/conversation_service.py - Serviço de Conversas

### Conceito: O que é uma Função?

Uma **função** é um bloco de código que executa uma tarefa específica e pode ser reutilizado.

```python
# Definir uma função
def saudar(nome):
    return f"Olá, {nome}!"

# Chamar a função
mensagem = saudar("João")
print(mensagem)  # Saída: "Olá, João!"
```

### Anatomia de uma função:

```python
def nome_da_funcao(parametro1: tipo1, parametro2: tipo2) -> tipo_retorno:
    """Docstring: documentação do que a função faz"""
    # código da função
    return resultado  # retorna algo
```

| Parte | Significado |
|-------|-------------|
| `def` | Palavra-chave que define uma função |
| `nome_da_funcao` | Nome que você escolhe (sem espaços) |
| `(parametro: tipo)` | Entrada que a função recebe |
| `-> tipo_retorno` | O tipo do que a função retorna |
| `return` | Palavra-chave para retornar um valor |

### Conceito: UUID

**UUID** (Universally Unique Identifier) é um código único de 32 caracteres (na verdade 36 com hifens).

```python
import uuid

conversation_id = str(uuid.uuid4())
# Exemplo: "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
```

### Por que não usar ID automático do MongoDB?

O MongoDB gera um `_id` automático, mas queremos um `conversation_id` legível e independente do banco.

### Conceito: async/await (Programação Assíncrona)

**Problema:** Quando você chama uma função que espera algo (como banco de dados), o programa **para** esperando a resposta. Isso é "bloqueante".

```python
# Código BLOQUEANTE (sync)
resultado = buscar_do_banco()  # Programa espera aqui
print(resultado)
proxima_funcao()  # Só executa depois que buscar_do_banco() terminar
```

**Solução:** Com `async/await`, o programa continua executando enquanto espera.

```python
# Código NÃO-BLOQUEANTE (async)
resultado = await buscar_do_banco()  # Pode fazer outras coisas enquanto espera
print(resultado)
proxima_funcao()  # Executa imediatamente (não espera)
```

### Quando usar async/await?

| Situação | Usar |
|---------|------|
| Operações de banco de dados | `async` |
| Requisições HTTP (APIs externas) | `async` |
| Operações de arquivo | `async` |
| Cálculos matemáticos | `sync` (normal) |
| Validação de dados | `sync` (normal) |

### Código criado:

```python
import uuid
from datetime import datetime
from app.database.mongo import db
from app.models.conversation import MessageInput
from app.services.classifier_service import classify_intent


async def create_conversation(data: MessageInput) -> dict:
    """
    Cria uma nova conversa no banco de dados.

    1. Classifica a intenção da mensagem
    2. Monta o dicionário com todos os dados
    3. Insere no MongoDB
    4. Retorna a conversa criada
    """
    classification = classify_intent(data.message)

    conversation = {
        "conversation_id": str(uuid.uuid4()),
        "name": data.name,
        "phone": data.phone,
        "message": data.message,
        "intent": classification["intent"],
        "status": "received",
        "suggested_response": generate_response(data.name, classification["intent"]),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    await db.conversations.insert_one(conversation)
    return conversation


def generate_response(name: str, intent: str) -> str:
    """
    Gera uma resposta personalizada baseada na intenção.
    """
    responses = {
        "comercial": f"Olá {name}, vou te ajudar com informações comerciais!",
        "suporte": f"Olá {name}, entendi seu problema. Vou acionar o time de suporte.",
        "satisfacao": f"Olá {name}, que ótimo! Fico feliz em ajudar!",
        "cancelamento": f"Olá {name}, lamento que queira cancelar. Vou verificar options para você.",
        "outro": f"Olá {name}, recebi sua mensagem! Em breve te respondo.",
    }
    return responses.get(intent, responses["outro"])


async def get_conversations(skip: int = 0, limit: int = 20) -> list:
    """
    too conversas com paginação.
    skip = quantos registros pular
    limit = máximo de registros a retornar
    """
    cursor = db.conversations.find().skip(skip).limit(limit)
    return await cursor.to_list(length=limit)


async def get_conversation_by_id(conversation_id: str) -> dict:
    """
    Busca uma conversa específica pelo ID.
    """
    return await db.conversations.find_one({"conversation_id": conversation_id})
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `import uuid` | Módulo para gerar identificadores únicos |
| `uuid.uuid4()` | Gera UUID aleatório de 32 caracteres |
| `str(uuid.uuid4())` | Converte para string legível |
| `async def` | Define função assíncrona |
| `await` | Espera operação I/O sem bloquear |
| `datetime.utcnow()` | Pega timestamp atual em UTC |
| `db.conversations.insert_one()` | Insere documento no MongoDB |
| `db.conversations.find()` | Busca documentos |
| `.find().skip().limit()` | too com paginação |
| `.to_list(length=limit)` | Converte cursor em lista |
| `.find_one()` | Encontra um documento específico |
| `dict.get(chave, default)` | Busca chave no dicionário, retorna default se não encontrar |

---

## 8. app/routes - Endpoints da API

### Conceito: O que é um Router?

**Router** é um grupo de rotas (endpoints) no FastAPI. Ele organiza endpoints relacionados.

```
┌─────────────────────────────────────────────┐
│  Router (webhooks)                          │
│  ├── POST /webhook/messages                │
│  └── POST /webhook/classify                │
└─────────────────────────────────────────────┘
```

No `main.py`, registramos assim:
```python
app.include_router(webhooks.router, prefix="/webhook")
# Todas as rotas do webhooks.router ganham prefix /webhook
```

### Conceito: Decorator `@router.get()`

Um **decorator** é um "envelope" que adiciona funcionalidade a uma função.

```python
@router.get("/health")  # ← decorator
def health_check():     # ← função
    return {"status": "healthy"}
```

É como pendurar um quadro na parede:
- A **parede** é o decorator (diz onde o quadro vai)
- O **quadro** é a função (o conteúdo)

### 8.1 app/routes/health.py - Health Check

O endpoint mais simples. Verifica se a API está online.

```python
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }
```

**Testando no navegador:**
```
http://localhost:8000/health
```
Resposta:
```json
{
  "status": "healthy",
  "timestamp": "2026-06-01T10:30:00"
}
```

### 8.2 app/routes/webhooks.py - Receber Mensagens

Endpoint principal que recebe mensagens via webhook.

```python
from fastapi import APIRouter, HTTPException
from app.models.conversation import MessageInput
from app.services.conversation_service import create_conversation

router = APIRouter()


@router.post("/messages")
async def receive_message(data<MessageInput):
    try:
        conversation = await create_conversation(data)
        return conversation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Conceito: try/except (Tratamento de Erros)

É como um "seguro" para erros:

```python
try:
    # Tenta executar isso
    resultado = await criar_conversa(data)
    return resultado
except Exception as e:
    # Se der erro, captura aqui
    raise HTTPException(status_code=500, detail=str(e))
```

**Sem try/except:**
- Se o banco cair, o usuário vê um erro feio do servidor
- Você não sabe o que aconteceu

**Com try/except:**
- Você pode retornar um erro bonitinho
- Pode logar o erro para debugging
-用户体验 é melhor

### Conceito: HTTPException

`HTTPException` é a forma do FastAPI retornar erros HTTP.

```python
raise HTTPException(status_code=404, detail="Conversation not found")
```

| Código | Categoria | Uso |
|--------|-----------|-----|
| 400 | Bad Request | Dados inválidos |
| 404 | Not Found | Recurso não existe |
| 422 | Unprocessable Entity | Validação falhou |
| 500 | Internal Server Error | Erro inesperado |

### 8.3 app/routes/conversations.py - Listar e Buscar Conversas

```python
from fastapi import APIRouter, HTTPException, Query
from app.services.conversation_service import (
    get_conversations,
    get_conversation_by_id,
)

router = APIRouter()


@router.get("")
async def list_conversations(
    skip: int = Query(default=0, description="Quantos registros pular"),
    limit: int = Query(default=20, description="Máximo de registros"),
):
    conversations = await get_conversations(skip=skip, limit=limit)
    return conversations


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    conversation = await get_conversation_by_id(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation
```

### Conceito: Query Parameter vs Path Parameter

**Path Parameter** → faz parte da **URL** (o caminho):

```
GET /conversations/abc123
                   ↑↑↑↑↑
              conversation_id = "abc123"
```

```python
@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    # conversation_id = "abc123"
```

**Query Parameter** → vai **depois do `?`** na URL:

```
GET /conversations?skip=10&limit=20
                ↑↑↑↑↑↑↑↑↑↑↑↑↑↑ Query Parameters
```

```python
skip: int = Query(default=0)
limit: int = Query(default=20)
```

**Resumo visual:**
```
http://localhost:8000/conversations/abc123?skip=10&limit=20
  ↑                ↑↑↑↑↑↑↑↑↑↑↑↑↑↑
                     Path             Query Parameters
                     Parameter
              (parte da URL)         (após o ?)
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `APIRouter()` | Cria um roteador de endpoints |
| `@router.get()` | Decorator que define rota GET |
| `@router.post()` | Decorator que define rota POST |
| `try/except` | Bloco para tratar erros |
| `Exception as e` | Captura qualquer erro genérico |
| `HTTPException` | Lança erro HTTP com código específico |
| `raise` | Lança uma exceção/erro |
| `Query(default=X)` | Define parâmetro de query string |
| `/conversations/{id}` | Path parameter |
| `status_code=404` | Recurso não encontrado |

---

## 9. app/main.py - Ponto de Entrada

### O main.py é o coração do projeto!

```
┌─────────────────────────────────────────────┐
│              main.py                        │
│                                             │
│   ♥ Inicia a aplicação                     │
│   ♥ Conecta no banco (startup)              │
│   ♥ Registra TODAS as rotas                │
│   ♥ Desconecta do banco (shutdown)         │
│   ♥ Define configurações do Swagger         │
└─────────────────────────────────────────────┘
```

| O que acontece sem main.py | Por quê |
|---------------------------|---------|
| API não inicia | Não tem `FastAPI()` |
| Rotas não funcionam | Não tem `include_router()` |
| Banco não conecta | Não tem `connect_to_mongo()` |
| Swagger vazio | Não tem `app = FastAPI(title=...)` |

### Conceito: Lifespan (Ciclo de Vida)

O **lifespan** gerencia o que acontece quando a API **inicia** e quando **encerra**.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Ao INICIAR - roda antes da API ficar disponível
    await connect_to_mongo()

    yield  # ← aqui a API está rodando

    # 2. Ao ENCERRAR - roda quando uvicorn para
    await close_mongo_connection()
```

### Fluxo completo:

```
1. uvicorn app.main:app
2. FastAPI inicia
3. lifespan: await connect_to_mongo()  ← MongoDB conecta
4. API fica rodando... (yield)
5. uvicorn para
6. lifespan: await close_mongo_connection()  ← MongoDB desconecta
```

### Conceito: Por que `def root()` não é `async`?

```python
@app.get("/")
def root():
    return {"message": "AI Support Backend API está rodando!"}
```

Esta função:
- **Não acessa banco** (não precisa await)
- **Não lê arquivo** (não precisa await)
- **Não faz requisição HTTP** (não precisa await)
- Só retorna um dicionário fixo

**Regra simples:**

| Situação | Usar |
|----------|------|
| Só retorna dados fixos | `def` (sync) |
| Faz cálculo simples | `def` (sync) |
| Acessa banco | `async def` |
| Faz requisição HTTP | `async def` |
| Lê arquivos | `async def` |

Se não tem `await` dentro da função, `def` é mais simples e correto.

### Código completo:

```python
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.routes import webhooks, conversations, health
from app.database.mongo import connect_to_mongo, close_mongo_connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    yield
    await close_mongo_connection()


app = FastAPI(
    title="AI Support Backend",
    description="Backend de atendimento automatizado com IA",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(health.router, tags=["Health"])
app.include_router(webhooks.router, prefix="/webhook", tags=["Webhooks"])
app.include_router(conversations.router, prefix="/conversations", tags=["Conversations"])


@app.get("/")
def root():
    return {"message": "AI Support Backend API está rodando!"}
```

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `lifespan` | Gerencia startup/shutdown da aplicação |
| `@asynccontextmanager` | Decorator que permite usar `yield` |
| `yield` | Pausa a função, continua quando a API está rodando |

### Por que usar `yield` no lifespan?

O `yield` é especial porque ele **pausa** a função sem terminá-la. É como um "pause/play" no meio da função.

#### Sem yield (maneira antiga):

Você precisaria de duas funções separadas para startup e shutdown:

```python
@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()
```

**Problema:** Código em dois lugares diferentes. Fácil de esquecer um.

#### Com yield (maneira moderna):

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()  # ← ANTES do yield (startup)
    yield                      # ← ponto de pausa
    await close_mongo_connection()  # ← DEPOIS do yield (shutdown)
```

**Vantagem:** Tudo organizado em um lugar só!

#### Como funciona?

```python
def contador():
    print("1 - antes do yield")
    yield "pausou aqui"
    print("2 - depois do yield")
    yield "pausou de novo"
    print("3 - fim")

gen = contador()
print(next(gen))  # Imprime "1 - antes do yield" e retorna "pausou aqui"
print(next(gen))  # Imprime "2 - depois do yield" e retorna "pausou de novo"
print(next(gen))  # Imprime "3 - fim" e StopIteration (acaba)
```

O `yield` **congela** a função no meio. A função só continua quando você chama `next()` de novo.

#### Por que `return` não funciona?

```python
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    return  # ❌ ERRADO! O código depois nunca roda!
    await close_mongo_connection()  # Nunca seria executado
```

O `return` **termina** a função. O `yield` **pausa** e permite continuar.

#### Resumo comparativo:

| Maneira | Problema |
|--------|----------|
| Duas funções (`@on_event`) | Código em dois lugares, fácil errar |
| `asynccontextmanager` + `yield` | Tudo em um lugar, organizado |

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `lifespan` | Gerencia startup/shutdown da aplicação |
| `@asynccontextmanager` | Decorator que permite usar `yield` |
| `yield` | Pausa a função, continua quando a API está rodando |
| `app.include_router()` | Registra rotas na aplicação |
| `prefix="/webhook"` | Adiciona prefixo a todas as rotas daquele router |
| `tags=["Webhooks"]` | Organiza endpoints no Swagger |
| `return` vs `yield` | return termina função, yield pausa |

---

## 10. app/utils/errors.py - Tratamento de Erros

### Conceito: HTTPException

FastAPI usa `HTTPException` para erros HTTP.

```python
from fastapi import HTTPException

raise HTTPException(status_code=404, detail="Conversation not found")
```

---

## 11. Docker e docker-compose.yml

### O que é Docker?

Docker empacota sua aplicação com todas as dependências em um **container**, garantindo que o projeto rode igual em qualquer lugar.

**Analogia:** É como uma caixa que contém tudo (código, bibliotecas, configurações) para sua aplicação funcionar, sem precisar instalar nada no computador.

### O que é docker-compose?

Permite definir e rodar **múltiplos containers** (ex: API + MongoDB) juntos com um único comando.

### O que é um Dockerfile?

É um arquivo que define **como construir** a imagem da sua aplicação.

```dockerfile
FROM python:3.11

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

| Instrução | Significado |
|-----------|-------------|
| `FROM python:3.11` | Imagem base do Python |
| `WORKDIR /app` | Pasta de trabalho dentro do container |
| `COPY requirements.txt .` | Copia arquivo de dependências |
| `RUN pip install` | Instala as dependências |
| `COPY . .` | Copia todo o código |
| `EXPOSE 8000` | Expõe a porta para fora do container |
| `CMD` | Comando para iniciar a aplicação |

### docker-compose.yml criado (versão moderna):

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongo:27017
      - DATABASE_NAME=ai_support
    depends_on:
      - mongo

  mongo:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

volumes:
  mongo_data:
```

**Nota:** A versão moderna do Docker Compose (v2+) não precisa do campo `version`.

### Conceitos aprendidos:

| Conceito | Explicação |
|----------|------------|
| `services:` | Seção onde definimos containers |
| `build: .` | Constrói imagem a partir do Dockerfile |
| `image: mongo:7` | Usa imagem oficial do Docker Hub |
| `ports: "host:container"` | Mapeia portas |
| `environment:` | Variáveis de ambiente |
| `depends_on:` | Define dependência entre serviços |
| `volumes:` | Persistência de dados |
| `mongo_data` | Nome do volume para salvar dados |
| `Dockerfile` | Receita para construir a imagem |

### Comandos Docker:

```bash
# Construir e rodar todos os serviços
docker compose up --build

# Rodar em segundo plano
docker compose up --build -d

# Parar serviços
docker compose down

# Ver logs de todos os serviços
docker compose logs -f

# Ver logs de um serviço específico
docker compose logs -f api
docker compose logs -f mongo
```

### ✅ Projeto rodando com sucesso!

```
🐳 Docker Compose está rodando com sucesso!

- API: http://localhost:8000
- MongoDB: porta 27017
- Health check: {"status":"healthy"}
```

---

## 12. README.md - Documentação do Projeto

### O que colocar no README?

O README é a **primeira impressão** do projeto. Deve incluir:

1. **Título e descrição** - O que o projeto faz
2. **Tecnologias** - Stack usada
3. **Como rodar** - Passo a passo de instalação
4. **Endpoints** - Lista de rotas da API
5. **Exemplos** - Request e Response de cada endpoint
6. **Aprendizados** - O que você aprendeu construindo

---

## 13. Testes com pytest

### Conceito: Por que testar?

Testes garantem que seu código **funciona como esperado** e **não quebra** quando você faz mudanças.

### pytest básico:

```bash
pip install pytest pytest-asyncio
pytest tests/ -v
```

### Estrutura de testes planejada:

```
tests/
├── conftest.py
├── test_health.py
├── test_webhooks.py
└── test_conversations.py
```

| Arquivo | Responsabilidade |
|---------|------------------|
| `tests/conftest.py` | Configuração compartilhada dos testes |
| `tests/test_health.py` | Testes da rota de saúde da API |
| `tests/test_webhooks.py` | Testes da rota que recebe mensagens |
| `tests/test_conversations.py` | Testes das rotas de conversas |

### O que é `conftest.py`?

O `conftest.py` é um arquivo especial do pytest.

Ele serve para guardar configurações e recursos que vários testes podem usar.

No nosso caso, criamos um `client` de teste para simular chamadas HTTP para a API.

```python
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)
```

### Explicação linha por linha do `conftest.py`

```python
import pytest
```

Importa o pytest, que é a biblioteca usada para escrever e executar testes.

```python
from fastapi.testclient import TestClient
```

Importa o `TestClient`, uma ferramenta do FastAPI que permite testar a API sem precisar abrir navegador e sem precisar fazer uma requisição real pela internet.

```python
from app.main import app
```

Importa a aplicação FastAPI criada no arquivo `app/main.py`.

Essa variável `app` é a API completa, com as rotas registradas.

```python
@pytest.fixture
```

Cria uma fixture.

Fixture é um recurso preparado pelo pytest para ser usado nos testes.

Em vez de criar o `TestClient` manualmente em cada teste, criamos uma vez aqui e pedimos pelo nome `client`.

```python
def client():
```

Define a função chamada `client`.

O nome da função vira o nome que os testes podem receber como parâmetro.

```python
    return TestClient(app)
```

Cria e retorna um cliente de teste apontando para a nossa aplicação FastAPI.

Com esse client, podemos fazer chamadas como:

```python
client.get("/health")
client.post("/webhook/messages", json={...})
```

### Primeiro teste: `tests/test_health.py`

```python
def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

### Explicação linha por linha do `test_health.py`

```python
def test_health_check(client):
```

Aqui criamos uma função de teste.

| Parte | Explicação |
|-------|------------|
| `def` | Palavra usada em Python para definir uma função |
| `test_health_check` | Nome da função de teste |
| `test_` | Prefixo obrigatório para o pytest encontrar o teste automaticamente |
| `client` | Fixture criada no `conftest.py` |

```python
    response = client.get("/health")
```

Aqui simulamos uma requisição HTTP.

| Parte | Explicação |
|-------|------------|
| `response` | Variável que guarda a resposta da API |
| `client.get(...)` | Faz uma chamada GET de teste |
| `"/health"` | Rota que queremos testar |

É como se estivéssemos chamando:

```text
GET /health
```

```python
    assert response.status_code == 200
```

Aqui verificamos se a API respondeu com sucesso.

| Parte | Explicação |
|-------|------------|
| `assert` | Confirma que uma condição é verdadeira |
| `response.status_code` | Código HTTP retornado pela API |
| `200` | Código HTTP que significa sucesso |

Se a resposta não for `200`, o teste falha.

```python
    assert response.json() == {"status": "healthy"}
```

Aqui verificamos o conteúdo da resposta.

| Parte | Explicação |
|-------|------------|
| `response.json()` | Converte a resposta para um dicionário Python |
| `{"status": "healthy"}` | Resultado esperado |

O teste completo significa:

```text
Quando eu chamar GET /health,
a API deve responder HTTP 200,
e o corpo da resposta deve ser {"status": "healthy"}.
```

### Testes que vamos criar

| Teste | Verifica |
|-------|----------|
| `test_health_check` | `GET /health` retorna `200` e status `"healthy"` |
| `test_receive_message_success` | `POST /webhook/messages` funciona com dados válidos |
| `test_receive_message_invalid_payload` | `POST /webhook/messages` retorna `422` se faltar campo obrigatório |
| `test_receive_message_empty_message` | `POST /webhook/messages` retorna `422` se `message` vier vazia |
| `test_list_conversations` | `GET /conversations` retorna uma lista |
| `test_list_conversations_with_pagination` | `GET /conversations` com `skip` e `limit` funciona |
| `test_get_conversation_not_found` | `GET /conversations/{id}` retorna `404` se não existir |

### Testando webhook: `tests/test_webhooks.py`

Esse arquivo testa a rota:

```text
POST /webhook/messages
```

O primeiro teste verifica o caso de sucesso: quando enviamos `phone` e `message` válidos.

```python
from app.routes import webhooks


def test_receive_message_success(client, monkeypatch):
    async def fake_create_conversation(data):
        return {
            "conversation_id": "conv-123",
            "phone": data.phone,
            "message": data.message,
            "intent": "suporte",
            "status": "received",
            "suggested_response": "Olá! Entendi seu problema. Vou acionar o time de suporte.",
        }

    monkeypatch.setattr(webhooks, "create_conversation", fake_create_conversation)

    response = client.post(
        "/webhook/messages",
        json={"phone": "5511999999999", "message": "Preciso de suporte"},
    )

    assert response.status_code == 200
    assert response.json()["conversation_id"] == "conv-123"
    assert response.json()["phone"] == "5511999999999"
    assert response.json()["message"] == "Preciso de suporte"
    assert response.json()["status"] == "received"
```

### Explicação linha por linha do `test_webhooks.py`

```python
from app.routes import webhooks
```

Importa o módulo de rotas do webhook.

Usamos esse import porque vamos substituir temporariamente uma função dentro desse módulo.

```python
def test_receive_message_success(client, monkeypatch):
```

Cria uma função de teste.

| Parte | Explicação |
|-------|------------|
| `test_receive_message_success` | Nome do teste |
| `client` | Cliente de teste criado no `conftest.py` |
| `monkeypatch` | Ferramenta do pytest para trocar algo temporariamente durante o teste |

Esse teste quer verificar se a rota funciona quando os dados enviados são válidos.

```python
async def fake_create_conversation(data):
```

Cria uma função falsa para imitar a função real `create_conversation`.

Ela é `async` porque a função real também é assíncrona.

Isso é importante porque a rota usa `await create_conversation(data)`.

```python
return {
    "conversation_id": "conv-123",
    "phone": data.phone,
    "message": data.message,
    "intent": "suporte",
    "status": "received",
    "suggested_response": "Olá! Entendi seu problema. Vou acionar o time de suporte.",
}
```

Retorna uma conversa falsa.

Esse retorno simula o que o service real devolveria depois de salvar no banco.

No teste, não queremos depender do MongoDB. Queremos testar só a rota.

```python
monkeypatch.setattr(webhooks, "create_conversation", fake_create_conversation)
```

Essa é a linha mais importante do teste.

Ela diz:

```text
Durante este teste, quando o módulo webhooks chamar create_conversation,
use fake_create_conversation no lugar.
```

Ou seja, trocamos a função real por uma função falsa apenas durante o teste.

Depois que o teste termina, o pytest desfaz essa troca automaticamente.

```python
response = client.post(
    "/webhook/messages",
    json={"phone": "5511999999999", "message": "Preciso de suporte"},
)
```

Simula uma requisição HTTP do tipo `POST`.

| Parte | Explicação |
|-------|------------|
| `client.post(...)` | Faz uma chamada POST de teste |
| `"/webhook/messages"` | Rota que queremos testar |
| `json={...}` | Corpo da requisição enviado para a API |

É como enviar:

```json
{
  "phone": "5511999999999",
  "message": "Preciso de suporte"
}
```

```python
assert response.status_code == 200
```

Confirma que a resposta foi sucesso.

```python
assert response.json()["conversation_id"] == "conv-123"
```

Confirma que a resposta tem o `conversation_id` esperado.

```python
assert response.json()["phone"] == "5511999999999"
```

Confirma que o telefone retornado é o mesmo enviado.

```python
assert response.json()["message"] == "Preciso de suporte"
```

Confirma que a mensagem retornada é a mesma enviada.

```python
assert response.json()["status"] == "received"
```

Confirma que o status da conversa é `"received"`.

### Ideia principal desse teste

```text
Esse teste verifica se POST /webhook/messages funciona
quando recebe phone e message válidos.
```

Ele não testa o MongoDB.

Ele não testa a lógica completa de salvar conversa.

Ele testa se a rota:

1. recebe os dados
2. chama a função de criação
3. devolve a resposta correta

### O que é `monkeypatch`?

`monkeypatch` é uma ferramenta do pytest para trocar algo temporariamente durante um teste.

Usamos quando queremos isolar uma parte do sistema.

Neste caso:

```text
Rota real -> chama service real -> salva no MongoDB
```

Mas no teste fizemos:

```text
Rota real -> chama service falso -> retorna dados falsos
```

Isso deixa o teste mais rápido, mais simples e independente do banco de dados.

### Testando payload inválido no webhook

O segundo teste do arquivo `tests/test_webhooks.py` verifica o que acontece quando a requisição não envia todos os campos obrigatórios.

```python
def test_receive_message_invalid_payload(client):
    response = client.post(
        "/webhook/messages",
        json={"phone": "5511999999999"},
    )

    assert response.status_code == 422
```

### Explicação linha por linha do teste de payload inválido

```python
def test_receive_message_invalid_payload(client):
```

Cria uma função de teste para o caso de dados inválidos.

O nome começa com `test_` para o pytest encontrar automaticamente.

```python
response = client.post(
    "/webhook/messages",
    json={"phone": "5511999999999"},
)
```

Envia uma requisição `POST` para a rota `/webhook/messages`.

Mas o JSON enviado tem apenas:

```json
{
  "phone": "5511999999999"
}
```

Ou seja, está faltando o campo obrigatório `message`.

```python
assert response.status_code == 422
```

Confirma que a API respondeu com status `422`.

O código `422` significa que a API recebeu a requisição, mas os dados enviados não são válidos para o formato esperado.

Neste caso, o erro acontece automaticamente por causa do Pydantic.

### Testando mensagem vazia no webhook

O terceiro teste verifica um caso diferente:

```text
O campo message existe, mas está vazio.
```

```python
def test_receive_message_empty_message(client):
    response = client.post(
        "/webhook/messages",
        json={"phone": "5511999999999", "message": ""},
    )

    assert response.status_code == 422
```

### Explicação linha por linha do teste de mensagem vazia

```python
def test_receive_message_empty_message(client):
```

Cria uma função de teste para verificar se a API rejeita mensagem vazia.

```python
response = client.post(
    "/webhook/messages",
    json={"phone": "5511999999999", "message": ""},
)
```

Envia uma requisição para `/webhook/messages` com dois campos:

```json
{
  "phone": "5511999999999",
  "message": ""
}
```

Aqui o campo `message` existe, mas o valor é uma string vazia.

```python
assert response.status_code == 422
```

Confirma que a API rejeitou a requisição.

### Por que mensagem vazia precisa de validação extra?

Se o modelo estiver assim:

```python
class MessageInput(BaseModel):
    phone: str
    message: str
```

O Pydantic entende que `message` precisa ser uma string.

Mas `""` também é uma string.

Então, sem validação extra, mensagem vazia pode passar.

Para impedir isso, usamos `Field(..., min_length=1)`.

### Atualização no modelo `MessageInput`

Arquivo:

```text
app/models/conversation.py
```

Código:

```python
from pydantic import BaseModel, Field
from typing import Optional


class MessageInput(BaseModel):
    phone: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)
    timestamp: Optional[str] = None
```

### Explicação do `Field(..., min_length=1)`

```python
phone: str = Field(..., min_length=1)
```

Significa:

| Parte | Explicação |
|-------|------------|
| `phone` | Nome do campo |
| `str` | Tipo esperado: texto |
| `Field(...)` | Configuração extra de validação do Pydantic |
| `...` | Campo obrigatório |
| `min_length=1` | Precisa ter pelo menos 1 caractere |

```python
message: str = Field(..., min_length=1)
```

Significa que `message`:

1. é obrigatório
2. precisa ser texto
3. não pode ser string vazia

### Diferença entre campo ausente e campo vazio

| Caso | Exemplo | Resultado esperado |
|------|---------|-------------------|
| Campo ausente | `{"phone": "5511999999999"}` | `422` |
| Campo vazio | `{"phone": "5511999999999", "message": ""}` | `422` |
| Campo válido | `{"phone": "5511999999999", "message": "Preciso de suporte"}` | `200` |

### Resumo dos testes do webhook

O arquivo `tests/test_webhooks.py` agora testa três situações:

| Teste | Situação | Resultado esperado |
|-------|----------|-------------------|
| `test_receive_message_success` | `phone` e `message` válidos | `200` |
| `test_receive_message_invalid_payload` | falta o campo `message` | `422` |
| `test_receive_message_empty_message` | `message` existe, mas está vazia | `422` |

### Correção do `tests/test_health.py`

Inicialmente, o arquivo `test_health.py` criava o `TestClient` dentro dele:

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
```

Mas isso ficou duplicado, porque o `client` já foi criado no `conftest.py`.

O arquivo corrigido ficou assim:

```python
def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

### Por que remover o `TestClient` do `test_health.py`?

Porque o `conftest.py` já tem:

```python
@pytest.fixture
def client():
    return TestClient(app)
```

Então qualquer teste pode receber `client` como parâmetro.

Isso evita repetição e deixa os testes padronizados.

### Diferença entre comparar uma chave e comparar o JSON inteiro

Antes o teste fazia:

```python
assert response.json()["status"] == "healthy"
```

Isso verifica apenas o campo `status`.

Depois trocamos para:

```python
assert response.json() == {"status": "healthy"}
```

Isso verifica a resposta inteira.

Neste caso, é melhor porque a rota `/health` deve retornar exatamente:

```json
{
  "status": "healthy"
}
```

### Testando conversas: `tests/test_conversations.py`

O arquivo `tests/test_conversations.py` testa as rotas:

```text
GET /conversations/
GET /conversations/?skip=10&limit=5
GET /conversations/{conversation_id}
```

Código final:

```python
from app.routes import conversations


def test_list_conversations(client, monkeypatch):
    async def fake_get_conversations(skip=0, limit=20):
        return [
            {
                "conversation_id": "conv-123",
                "phone": "5511999999999",
                "message": "Preciso de suporte",
                "intent": "suporte",
                "status": "received",
            }
        ]

    monkeypatch.setattr(conversations, "get_conversations", fake_get_conversations)

    response = client.get("/conversations/")

    assert response.status_code == 200
    assert response.json() == {
        "conversations": [
            {
                "conversation_id": "conv-123",
                "phone": "5511999999999",
                "message": "Preciso de suporte",
                "intent": "suporte",
                "status": "received",
            }
        ],
        "skip": 0,
        "limit": 20,
    }


def test_list_conversations_with_pagination(client, monkeypatch):
    async def fake_get_conversations(skip=0, limit=20):
        return []

    monkeypatch.setattr(conversations, "get_conversations", fake_get_conversations)

    response = client.get("/conversations/?skip=10&limit=5")

    assert response.status_code == 200
    assert response.json() == {"conversations": [], "skip": 10, "limit": 5}


def test_get_conversation_not_found(client, monkeypatch):
    async def fake_get_conversation_by_id(conversation_id):
        return None

    monkeypatch.setattr(
        conversations,
        "get_conversation_by_id",
        fake_get_conversation_by_id,
    )

    response = client.get("/conversations/nao-existe")

    assert response.status_code == 404
    assert response.json() == {"detail": "Conversation not found"}
```

### Por que refazer `test_conversations.py`?

O teste antigo esperava que a rota retornasse uma lista direta:

```python
assert isinstance(response.json(), list)
```

Mas a rota real retorna um objeto com três campos:

```python
{
    "conversations": conversations,
    "skip": skip,
    "limit": limit
}
```

Então o teste precisava validar o formato real da API.

### Primeiro teste de conversas: listar conversas

```python
def test_list_conversations(client, monkeypatch):
```

Cria o teste para a rota que lista conversas.

Recebe:

| Parâmetro | Para que serve |
|-----------|----------------|
| `client` | Fazer chamadas HTTP de teste |
| `monkeypatch` | Substituir temporariamente a função que busca no banco |

```python
async def fake_get_conversations(skip=0, limit=20):
```

Cria uma função falsa que imita `get_conversations`.

Ela é `async` porque a função real também é assíncrona.

```python
return [
    {
        "conversation_id": "conv-123",
        "phone": "5511999999999",
        "message": "Preciso de suporte",
        "intent": "suporte",
        "status": "received",
    }
]
```

Retorna uma lista falsa com uma conversa.

Isso evita acessar o MongoDB durante o teste.

```python
monkeypatch.setattr(conversations, "get_conversations", fake_get_conversations)
```

Troca a função real `get_conversations` pela função falsa `fake_get_conversations`.

Durante esse teste, a rota não busca nada no banco.

```python
response = client.get("/conversations/")
```

Chama a rota `GET /conversations/`.

```python
assert response.status_code == 200
```

Confirma que a rota respondeu com sucesso.

```python
assert response.json() == {
    "conversations": [...],
    "skip": 0,
    "limit": 20,
}
```

Confirma que a resposta tem exatamente o formato esperado.

### Segundo teste de conversas: paginação

```python
def test_list_conversations_with_pagination(client, monkeypatch):
```

Cria um teste para verificar os parâmetros de paginação.

```python
response = client.get("/conversations/?skip=10&limit=5")
```

Chama a rota passando query parameters:

| Parâmetro | Significado |
|-----------|-------------|
| `skip=10` | Pular os primeiros 10 registros |
| `limit=5` | Retornar no máximo 5 registros |

```python
assert response.json() == {"conversations": [], "skip": 10, "limit": 5}
```

Confirma que a API entendeu os parâmetros e devolveu esses valores na resposta.

### Terceiro teste de conversas: conversa não encontrada

```python
def test_get_conversation_not_found(client, monkeypatch):
```

Cria um teste para quando buscamos uma conversa que não existe.

```python
async def fake_get_conversation_by_id(conversation_id):
    return None
```

Cria uma função falsa que sempre retorna `None`.

Em Python, `None` significa ausência de valor.

Aqui ele representa:

```text
Nenhuma conversa foi encontrada.
```

```python
monkeypatch.setattr(
    conversations,
    "get_conversation_by_id",
    fake_get_conversation_by_id,
)
```

Troca a função real `get_conversation_by_id` pela função falsa.

```python
response = client.get("/conversations/nao-existe")
```

Chama a rota tentando buscar uma conversa com ID inexistente.

```python
assert response.status_code == 404
```

Confirma que a API respondeu `404`.

`404` significa que o recurso não foi encontrado.

```python
assert response.json() == {"detail": "Conversation not found"}
```

Confirma que a mensagem de erro é a esperada.

### Status final dos testes criados

| Arquivo | Teste | Status |
|---------|-------|--------|
| `tests/test_health.py` | `test_health_check` | Criado |
| `tests/test_webhooks.py` | `test_receive_message_success` | Criado |
| `tests/test_webhooks.py` | `test_receive_message_invalid_payload` | Criado |
| `tests/test_webhooks.py` | `test_receive_message_empty_message` | Criado |
| `tests/test_conversations.py` | `test_list_conversations` | Criado |
| `tests/test_conversations.py` | `test_list_conversations_with_pagination` | Criado |
| `tests/test_conversations.py` | `test_get_conversation_not_found` | Criado |

### Observação sobre rodar os testes

Tentamos rodar localmente com:

```bash
pytest tests/ -v
```

Mas o terminal local respondeu:

```text
zsh:1: command not found: pytest
```

Isso significa que o pytest não está instalado no ambiente local fora do container.

Como o projeto usa Docker, o caminho recomendado é rodar dentro do container:

```bash
docker compose exec api pytest tests/ -v
```

Se o container já estava rodando antes dos arquivos de teste serem criados, talvez seja necessário reconstruir a imagem:

```bash
docker compose up --build
```

Depois, em outro terminal:

```bash
docker compose exec api pytest tests/ -v
```

### Por que talvez precise de `docker compose up --build`?

O `Dockerfile` copia os arquivos do projeto para dentro da imagem no momento do build:

```dockerfile
COPY ai-support-backend-fastapi/ .
```

Isso significa que se criamos ou alteramos arquivos depois que o container já estava rodando, o container antigo pode não enxergar essas mudanças.

Reconstruir a imagem garante que os testes novos entrem dentro do container.

### Como rodar os testes no Docker

Como o projeto roda em container, o caminho combinado para testar é:

```bash
# Entrar no container da API
docker compose exec api bash

# Rodar os testes
pytest tests/ -v
```

Também é possível rodar em um único comando:

```bash
docker compose exec api pytest tests/ -v
```

### Conceitos aprendidos nos testes

| Conceito | Explicação |
|----------|------------|
| `pytest` | Ferramenta para escrever e executar testes |
| `tests/` | Pasta onde ficam os testes automatizados |
| `test_` | Prefixo usado para o pytest encontrar testes |
| `assert` | Verifica se uma condição é verdadeira |
| `fixture` | Recurso preparado para ser reutilizado nos testes |
| `TestClient` | Cliente de teste do FastAPI |
| `response.status_code` | Código HTTP retornado pela API |
| `response.json()` | Corpo da resposta convertido para dicionário Python |
| `200` | Sucesso |
| `404` | Recurso não encontrado |
| `422` | Dados inválidos enviados para a API |

---

## Resumo dos Conceitos Aprendidos

| Conceito | Onde Usamos |
|----------|-------------|
| Pydantic BaseSettings | `app/config.py` |
| Motor (async MongoDB) | `app/database/mongo.py` |
| Pydantic Models | `app/models/conversation.py` |
| Services (lógica de negócio) | `app/services/` |
| APIRouter | `app/routes/` |
| Lifespan (startup/shutdown) | `app/main.py` |
| HTTPException (erros) | `app/utils/errors.py` |
| Docker + Compose | `docker-compose.yml` |
| pytest | `tests/` |

---

## Dúvidas Frequentes (FAQ)

### Pydantic funciona com código sync e async?

**Sim!** Pydantic é independente de async/sync. Ele só valida dados.

### Por que `def root()` não é `async`?

Porque não tem `await` dentro. Só usa `async` se tiver operações de I/O.

### Qual a diferença entre dotenv e pydantic-settings?

- `dotenv` = lê arquivo `.env`
- `pydantic-settings` = lê variáveis E valida tipos

### O que faz o main.py?

É o coração do projeto: inicia API, conecta banco, registra rotas.

### Para que serve o lifespan?

Roda código ao iniciar (startup) e ao encerrar (shutdown).

---

## 14. Logs Estruturados com Structlog

### O que é Logging Estruturado?

**Logging** = registrar o que acontece no seu código (para debugar depois)
**Estruturado** = em formato JSON, fácil de ler por máquinas

### Por que usar?

❌ **Sem logs estruturados:**
```
API rodando
Conectado ao banco
Mensagem recebida
Erro ao salvar
```
→ Você fica confuso, não sabe o que falhou

✅ **Com logs estruturados:**
```json
{"event": "application_startup", "timestamp": "2026-06-03T22:40:30Z"}
{"event": "mongodb_connected", "timestamp": "2026-06-03T22:40:30Z"}
{"event": "webhook_received", "name": "João", "phone": "5599999", "message_length": 45}
{"event": "conversation_saved", "conversation_id": "abc123", "intent": "comercial"}
```
→ Você vê exatamente o que aconteceu, com dados contextuais

### Structlog vs Loguru vs Python logging

| Opção | Complexidade | Profissional | Melhor Para |
|-------|-------------|-------------|-----------|
| **Python logging** | Baixa | Básico | Projetos pequenos |
| **Loguru** | Baixa | Média | Desenvolvimento local |
| **Structlog** | Média | Alta | Produção com observabilidade |

### Como implementamos:

#### 1. Instalação
```bash
pip install structlog==24.1.0 python-json-logger==2.0.7
```

#### 2. Configuração (`app/logging_config.py`)

```python
import structlog
import logging

def setup_logging() -> None:
    """Configure structlog with JSON output for structured logging."""
    
    # Configure Python's standard logging
    logging.basicConfig(
        format="%(message)s",
        level=logging.INFO,
        handlers=[logging.StreamHandler()],
    )

    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),  # Adiciona timestamp
            structlog.processors.StackInfoRenderer(),      # Stack traces
            structlog.processors.format_exc_info,          # Exceções
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),            # JSON output
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

def get_logger(name: str) -> structlog.typing.FilteringBoundLogger:
    """Get a logger instance."""
    return structlog.get_logger(name)
```

#### 3. Uso no código

```python
from app.logging_config import get_logger

logger = get_logger(__name__)

# Log de info
logger.info("webhook_received", name=data.name, phone=data.phone)

# Log de erro
try:
    await mongo.db.conversations.insert_one(conversation)
except Exception as e:
    logger.error("conversation_save_failed", error=str(e))

# Log de warning
logger.warning("conversation_not_found", conversation_id=conversation_id)
```

#### 4. Estrutura de um log

```json
{
  "event": "webhook_received",           ← O que aconteceu
  "name": "João",                         ← Contexto 1
  "phone": "5599999",                     ← Contexto 2
  "message_length": 45,                   ← Contexto 3
  "logger": "app.services.conversation_service",  ← Onde foi logado
  "level": "info",                        ← Nível (info, warning, error)
  "timestamp": "2026-06-03T22:41:15Z"    ← Quando aconteceu (ISO format)
}
```

### Procesadores do Structlog (O que cada linha faz)

| Processador | Função |
|-----------|--------|
| `filter_by_level` | Filtra logs por nível (INFO, ERROR, etc) |
| `add_logger_name` | Adiciona qual arquivo logou |
| `add_log_level` | Adiciona nível do log (info, error, warning) |
| `TimeStamper` | Adiciona timestamp em formato ISO |
| `StackInfoRenderer` | Mostra stack trace em caso de erro |
| `format_exc_info` | Formata exceções |
| `JSONRenderer` | Converte tudo para JSON |

### Visualizar logs

#### Em tempo real
```bash
docker compose logs api -f
```

#### Últimas 50 linhas
```bash
docker compose logs api --tail=50
```

#### Filtrar por evento
```bash
docker compose logs api | grep "webhook_received"
docker compose logs api | grep "error"
```

#### Salvar em arquivo
```bash
docker compose logs api > logs.txt
```

### Exemplos de logs do projeto

**Startup:**
```json
{"event": "application_startup", "timestamp": "2026-06-03T22:40:30.545489Z", "level": "info"}
{"event": "mongodb_connected", "timestamp": "2026-06-03T22:40:30.562543Z", "level": "info"}
```

**Webhook recebido e processado:**
```json
{"event": "webhook_received", "name": "João", "phone": "5585999999999", "message_length": 45, "logger": "app.services.conversation_service", "level": "info", "timestamp": "2026-06-03T22:41:15.123456Z"}
{"event": "intent_classified", "intent": "comercial", "confidence": 0.9, "logger": "app.services.conversation_service", "level": "info", "timestamp": "2026-06-03T22:41:15.234567Z"}
{"event": "conversation_saved", "conversation_id": "550e8400-e29b-41d4-a716-446655440000", "intent": "comercial", "logger": "app.services.conversation_service", "level": "info", "timestamp": "2026-06-03T22:41:16.345678Z"}
```

**Erro:**
```json
{"event": "conversation_save_failed", "error": "duplicate key error", "conversation_id": "550e8400-e29b-41d4-a716-446655440000", "logger": "app.services.conversation_service", "level": "error", "timestamp": "2026-06-03T22:41:16.456789Z"}
```

**Conversas recuperadas:**
```json
{"event": "fetching_conversations", "skip": 0, "limit": 20, "logger": "app.services.conversation_service", "level": "info", "timestamp": "2026-06-03T22:42:00.567890Z"}
{"event": "conversations_retrieved", "count": 3, "logger": "app.services.conversation_service", "level": "info", "timestamp": "2026-06-03T22:42:00.678901Z"}
```

### Conceitos Aprendidos com Structlog

| Conceito | Explicação |
|----------|-----------|
| **Event** | O que aconteceu (webhook_received, conversation_saved, etc) |
| **Context** | Dados adicionais sobre o evento (name, phone, conversation_id) |
| **Timestamp** | Quando aconteceu (automático, formato ISO) |
| **Logger name** | Qual arquivo gerou o log |
| **Level** | Severidade (info, warning, error, debug) |
| **JSON output** | Fácil para máquinas ler (ideal para observabilidade) |
| **Processors** | Transformam os dados antes de salvar |

### Próximo passo: Observabilidade

Com logs estruturados em JSON, você pode integrar com:
- **Grafana Loki** - Dashboard visual de logs
- **ELK Stack** - Elasticsearch + Logstash + Kibana
- **Datadog** - Plataforma enterprise de observabilidade
- **New Relic** - Monitoring e APM

---

*Documento atualizado em: 2026-06-03*
