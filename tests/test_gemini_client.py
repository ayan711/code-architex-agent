from __future__ import annotations

import unittest

from cloud_dev_agent.services.llm.gemini_client import GeminiClient


class StubGeminiClient(GeminiClient):
    def __init__(self) -> None:
        super().__init__(api_key="test-key")
        self.last_payload: dict[str, object] | None = None

    def _post_json(self, *, model: str, payload: dict[str, object]) -> dict[str, object]:
        self.last_payload = payload
        self.last_model = model
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": (
                                    '{"title":"Build API","summary":"Build API",'
                                    '"package_name":"api_app","app_type":"api-service",'
                                    '"features":["fastapi"],"dependencies":["fastapi","uvicorn"],'
                                    '"assumptions":["Python 3.11 is available."],'
                                    '"acceptance_criteria":["The API starts successfully."]}'
                                )
                            }
                        ]
                    }
                }
            ]
        }


class GeminiClientTests(unittest.TestCase):
    def test_generate_json_builds_structured_request(self) -> None:
        client = StubGeminiClient()

        payload = client.generate_json(
            model="gemini-2.0-flash",
            system_instruction="Interpret software requirements.",
            prompt="Build a FastAPI service.",
            response_schema={"type": "OBJECT", "properties": {}},
        )

        self.assertEqual(payload["app_type"], "api-service")
        assert client.last_payload is not None
        config = client.last_payload["generationConfig"]
        self.assertEqual(client.last_model, "gemini-2.0-flash")
        self.assertEqual(config["responseMimeType"], "application/json")


if __name__ == "__main__":
    unittest.main()
