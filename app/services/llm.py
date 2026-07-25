import requests


class LLMService:

    def ask(self, prompt):

        response = requests.post(

            "http://localhost:11434/api/generate",

            json={

                "model": "qwen3:4b",

                "prompt": prompt,

                "stream": False

            }

        )

        data = response.json()

        return data["response"]