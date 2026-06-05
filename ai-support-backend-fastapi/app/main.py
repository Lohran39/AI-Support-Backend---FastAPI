"""
Cria a aplicação FastAPI
Conecta ao banco ao iniciar
Registra todas as rotas
Desconecta ao encerrar
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.routes import webhooks, conversations, health
from app.database.mongo import connect_to_mongo, close_mongo_connection
from app.logging_config import setup_logging, get_logger

# Setup logging
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("application_startup")
    await connect_to_mongo()  
    logger.info("mongodb_connected")
    yield
    logger.info("application_shutdown")
    await close_mongo_connection()
    logger.info("mongodb_disconnected")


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
