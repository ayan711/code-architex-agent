from __future__ import annotations

import unittest

from cloud_dev_agent.services.llm.openai_client import OpenAIClient


class StubOpenAIClient(OpenAIClient):
    def __init__(self) -> None:
        super().__init__(api_key="test-key")
        self.last_payload: dict[str, object] | None = None

    def _post_json(self, *, payload: dict[str, object]) -> dict[str, object]:
        self.last_payload = payload
        return {
            "choices": [
                {
                    "message": {
                        "content": (
                            '{"title":"Build API","summary":"Build API","package_name":"api_app",'
                            '"app_type":"api-service","features":["fastapi"],'
                            '"dependencies":["fastapi","uvicorn"],'
                            '"assumptions":["Python 3.11 is available."],'
                            '"acceptance_criteria":["The API starts successfully."]}'
                        )
                    }
                }
            ]
        }


class OpenAIClientTests(unittest.TestCase):
    def test_generate_json_builds_structured_request(self) -> None:
        client = StubOpenAIClient()

        payload = client.generate_json(
            model="gpt-4o-mini",
            system_instruction="Interpret software requirements.",
            prompt="Build a FastAPI service.",
            response_schema={"type": "object", "properties": {}},
        )

        self.assertEqual(payload["app_type"], "api-service")
        assert client.last_payload is not None
        response_format = client.last_payload["response_format"]
        self.assertEqual(client.last_payload["model"], "gpt-4o-mini")
        self.assertEqual(response_format["type"], "json_schema")


if __name__ == "__main__":
    unittest.main()
