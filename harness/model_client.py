import os
from litellm import completion


class DeepSeekModelClient:
    def __init__(self, model_name="deepseek/deepseek-chat", temperature=0.0):
        self.model_name = model_name
        self.temperature = temperature

        if not os.getenv("DEEPSEEK_API_KEY"):
            raise EnvironmentError(
                "Please set DEEPSEEK_API_KEY before running the agent."
            )

    def generate(self, messages):
        response = completion(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
        )

        return response["choices"][0]["message"]["content"]