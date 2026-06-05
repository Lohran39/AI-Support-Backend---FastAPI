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
