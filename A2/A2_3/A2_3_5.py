import os
import requests
import json
from dotenv import load_dotenv

load_dotenv("D:\AIMaster\.env")

class BaseLLM():
    def chat(self, text, messages=None):
        return self._chat(self, text, messages=messages)
    def _chat(self, text, messages=None):
        raise NotImplementedError

class DeepseekLLM(BaseLLM):
    def __init__(self, system_prompt=None):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        self.system_prompt = system_prompt or "你是一个热情友好、知识渊博的AI助手"
        self.history = [{"role": "system", "content": self.system_prompt}]

    def reset_history(self):
        self.history = [{"role": "system", "content": self.system_prompt}]

    def chat(self, text, role="user"):
        self.history.append({"role": role, "content": text})
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "deepseek-chat",
            "messages": self.history,
            "temperature": 0.7
        }
        try:
            resp = requests.post(self.api_url, headers=headers, data=json.dumps(payload), timeout=200)
            res_json = resp.json()

            if "choices" in res_json and res_json["choices"]:
                reply = res_json["choices"][0]["message"]["content"]
                self.history.append({"role": "assistant", "content": reply})
                return reply

            return f"[DeepSeek] API Error: {res_json}"

        except Exception as e:
            return f"DeepSeek Exception: {e}"

if __name__ == "__main__":

    llm = DeepseekLLM(system_prompt="请你扮演我的腹黑傲娇的25岁男友")

    print("Welcome to the ChatBot!")

    while True:
        user_input = input("User:")

        if user_input.strip().lower() in ["exit", "e", "quit", "q", "bye"]:
            print("The chat is end.")
            break

        reply = llm.chat(user_input)
        print("AI:", reply)