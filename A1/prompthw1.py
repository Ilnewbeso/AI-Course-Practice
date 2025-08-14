from openai import OpenAI
from functools import lru_cache

class BaseLLM:
    @lru_cache(maxsize=1024)
    def chat(self, text):
        return self._chat(text)
    
    def _chat(self, text):
        raise NotImplementedError

class OpenAILLM(BaseLLM):
    def __init__(self):
        self.client = OpenAI(
            api_key="sk-2c074bca91ad4dfa94e9da7d4c7ba4aa",
            base_url="https://api.deepseek.com"
        )
        
    def chat(self, text, messages=[], stops=None):
        if not messages:
            messages = [{"role": "user", "content": text}]
        response = self.client.chat.completions.create(
            model="deepseek-coder",
            messages=messages,
            stream=False,
            stop=stops,
        )
        # for chunk in response:
        #     yield chunk
        return response.choices[0].message.content
    
deepseek_bot = OpenAILLM()
result = deepseek_bot.chat("你是谁你是哪个公司开发的")
print(result)