"""Calls a local model through Ollama. This is the only file that knows which provider we use."""

import json
import os
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 120  # the first call also loads the model into memory
CONTEXT_TOKENS = 8192  # Ollama's default of 4096 could cut off long logs
MAX_ANSWER_TOKENS = 700


class ModelError(Exception):
    """The model could not give an answer."""


class OllamaModel:
    def __init__(self, name: str):
        if name.endswith("cloud"):
            raise ModelError("Cloud models are not supported. Logs must stay on this computer.")
        self.name = name
        self.url = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/") + "/api/chat"

    def __call__(self, instructions: str, data: str, schema: dict) -> str:
        """Send one question and return the raw answer. The model gets no tools."""
        body = {
            "model": self.name,
            "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": data}],
            "format": schema,
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0,  # the same question should get the same answer
                "num_ctx": CONTEXT_TOKENS,
                "num_predict": MAX_ANSWER_TOKENS,
            },
        }
        request = urllib.request.Request(
            self.url, json.dumps(body).encode(), {"Content-Type": "application/json"}
        )
        # Never send logs through a web proxy.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                return json.load(response)["message"]["content"]
        except urllib.error.HTTPError as error:
            hint = f" Try: ollama pull {self.name}" if error.code == 404 else ""
            raise ModelError(f"Ollama returned status {error.code}.{hint}") from error
        except TimeoutError as error:
            raise ModelError(f"The model took longer than {TIMEOUT_SECONDS} seconds.") from error
        except OSError as error:
            raise ModelError("Could not reach Ollama. Is it running?") from error
