import os

from litellm import acompletion


class LLMGateway:
    def __init__(self) -> None:
        self.default_model = "openrouter/free"
        self.api_key = os.getenv("OPENROUTER_API_KEY")

        if not self.api_key:
            raise ValueError("OPENROUTER API KEY is missing")

    async def generate(self, message, model=None):
        response = await acompletion(
            model=model or self.default_model, messages=message, api_key=self.api_key
        )
        return response.choices[0].message.content


llm_gateway = LLMGateway()


