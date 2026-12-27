import pytest
from fastapi.testclient import TestClient

import app as api
from lead_agent.storage import ChatStore
from tests.fakes import DOWN, FIRST_MESSAGE, lead_line, make_agent


@pytest.fixture
def client(tmp_path):
    with TestClient(api.app) as test_client:
        api.app.state.store = ChatStore(str(tmp_path / "test.db"))
        yield test_client


def use(replies):
    agent, backend = make_agent(replies)
    api.app.state.agent = agent
    return backend


def send(client, message, conversation_id=None):
    body = {"message": message}
    if conversation_id:
        body["conversation_id"] = conversation_id
    return client.post("/api/v1/chat", json=body)


def test_second_message_includes_the_earlier_chat(client):
    backend = use(["What is your name?", "Thanks Ada."])
    first = send(client, "I sell clothes").json()
    send(client, "I'm Ada", first["conversation_id"])
    sent = [m["content"] for m in backend.calls[1][1:]]
    assert sent == ["I sell clothes", first["reply"], "I'm Ada"]


def test_chats_are_kept_apart(client):
    backend = use(["a", "b"])
    send(client, "Hello", "08010000001")
    send(client, "Hi", "08010000002")
    assert [m["content"] for m in backend.calls[1][1:]] == ["Hi"]


def test_finished_lead_is_saved_and_chat_closes(client):
    backend = use([lead_line()])
    done = send(client, FIRST_MESSAGE).json()
    again = send(client, "Thanks", done["conversation_id"]).json()
    assert done["finished"] and again["finished"] and again["reply"] == api.CLOSED_REPLY
    assert len(backend.calls) == 1
    assert client.get("/api/v1/leads").json()[0]["name"] == "Sara"
    saved = client.get(f"/api/v1/conversations/{done['conversation_id']}").json()
    assert len(saved["messages"]) == 4


def test_nothing_is_saved_when_the_model_fails(client):
    use([DOWN])
    assert send(client, "Hello", "abc").status_code == 503
    assert client.get("/api/v1/conversations/abc").status_code == 404
