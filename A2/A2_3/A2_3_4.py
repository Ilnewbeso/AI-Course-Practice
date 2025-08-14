import os
import requests
import json
from dotenv import load_dotenv

load_dotenv("D:\AIMaster\.env")

class BaseLLM():
    def chat(self, text, messages=None):
        return self._chat(text, messages=messages)
    def _chat(self, text, messages=None):
        raise NotImplementedError
    
class DeepseekLLM(BaseLLM):
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        self.history = []

    def reset_history(self):
        self.history = []
    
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

    llm = DeepseekLLM()
    print("Welcome to the ChatBot!\n")
    while True:
        user_input = input("User:")

        if user_input.strip().lower() in ["exit", "quit", "bye", "q", "e"]:
            print("This round is over.\n")
            break

        reply = llm.chat(user_input)
        print("AI:",reply)