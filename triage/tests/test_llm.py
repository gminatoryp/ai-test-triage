"""Tests the Ollama client against a tiny local server, not a real model."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from triage import llm


@pytest.fixture
def server(monkeypatch):
    state = {"status": 200, "body": {"message": {"content": "hello"}}, "requests": []}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            state["requests"].append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(state["status"])
            self.end_headers()
            self.wfile.write(json.dumps(state["body"]).encode())

        def log_message(self, *args):
            pass

    web_server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=web_server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OLLAMA_URL", f"http://127.0.0.1:{web_server.server_port}")
    yield state
    web_server.shutdown()
    web_server.server_close()


def test_sends_the_question_without_tools(server):
    assert llm.OllamaModel("some-model")("rules", "logs", {"type": "object"}) == "hello"
    [request] = server["requests"]
    assert [message["content"] for message in request["messages"]] == ["rules", "logs"]
    assert request["format"] == {"type": "object"}
    assert request["options"]["temperature"] == 0
    assert "tools" not in request


def test_a_missing_model_says_how_to_get_it(server):
    server["status"] = 404
    with pytest.raises(llm.ModelError, match="ollama pull some-model"):
        llm.OllamaModel("some-model")("", "", {})


def test_ollama_not_running(monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", "http://127.0.0.1:9")
    with pytest.raises(llm.ModelError, match="Is it running"):
        llm.OllamaModel("some-model")("", "", {})


@pytest.mark.parametrize("name", ["gemma4:cloud", "gemma4:31b-cloud"])
def test_cloud_models_are_refused(name):
    with pytest.raises(llm.ModelError, match="stay on this computer"):
        llm.OllamaModel(name)
