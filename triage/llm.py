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
    def __init__(self, name: str, context: int = CONTEXT_TOKENS, answer: int = MAX_ANSWER_TOKENS, timeout: int = TIMEOUT_SECONDS,
                 think: bool = False, temperature: float = 0):
        if name.endswith("cloud"):
            raise ModelError("Cloud models are not supported. Logs must stay on this computer.")
        self.name, self.context, self.answer, self.timeout = name, context, answer, timeout
        self.think, self.temperature = think, temperature
        self.url = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/") + "/api/chat"

    def __call__(self, instructions: str, data: str, schema: dict) -> str:
        """Send one question and return the raw answer. The model gets no tools."""
        body = {
            "model": self.name,
            "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": data}],
            "format": schema,
            "stream": False,
            "think": self.think,
            "options": {
                "temperature": self.temperature,  # 0: the same question should get the same answer
                "seed": 1,  # above 0, this still makes a run repeatable
                "num_ctx": self.context,
                "num_predict": self.answer,
            },
        }
        request = urllib.request.Request(
            self.url, json.dumps(body).encode(), {"Content-Type": "application/json"}
        )
        # Never send logs through a web proxy.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(request, timeout=self.timeout) as response:
                return json.load(response)["message"]["content"]
        except urllib.error.HTTPError as error:
            hint = f" Try: ollama pull {self.name}" if error.code == 404 else ""
            raise ModelError(f"Ollama returned status {error.code}.{hint}") from error
        except TimeoutError as error:
            raise ModelError(f"The model took longer than {self.timeout} seconds.") from error
        except OSError as error:
            raise ModelError("Could not reach Ollama. Is it running?") from error
