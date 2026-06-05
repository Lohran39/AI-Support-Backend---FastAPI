INTENTS = {
    "comercial": ["preço", "custo", "valor", "orçamento", "contratar", "plano"],
    "suporte": ["erro", "problema", "bug", "não funciona", "ajuda"],
    "satisfacao": ["obrigado", "excelente", "ótimo", "elogio"],
    "cancelamento": ["cancelar", "devolver", "reembolso"],
}

def classify_intent(message: str) -> dict:
    message_lower = message.lower()

    for intent, keywords in INTENTS.items():
        for keyword in keywords:
            if keyword in message_lower:
                return {
                    "intent": intent,
                    "confidence": 0.9
                }

    return {
        "intent": "outro",
        "confidence": 0.5
    }

