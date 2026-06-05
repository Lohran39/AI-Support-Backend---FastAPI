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


def test_receive_message_invalid_payload(client):
    response = client.post(
        "/webhook/messages",
        json={"phone": "5511999999999"},
    )

    assert response.status_code == 422


def test_receive_message_empty_message(client):
    response = client.post(
        "/webhook/messages",
        json={"phone": "5511999999999", "message": ""},
    )

    assert response.status_code == 422
