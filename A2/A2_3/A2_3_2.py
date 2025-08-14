from email import message
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv("D:\AIMaster\.env")

class BaseLLM:
    def chat (self, text, messages=None):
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

    def _chat(self, text, messages=None):
        if messages is not None:
            self.history = messages
        self.history.append({"role": "user", "content": text})
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "deepseek-chat",
            "messages": self.history,
            "temperature": 0.7
        }
        resp = requests.post(self.api_url, headers=headers, data=json.dumps(payload), timeout=200)
        res_json = resp.json()

        if "choices" in res_json and res_json["choices"]:
            reply = res_json["choices"][0]["message"]["content"]
            self.history.append({"role": "assistant", "content": reply})
            return reply
        return f"[DeepSeek] API Error: {res_json}"

# 含记忆的多轮对话
llm = DeepseekLLM()
# print(llm.chat("你好,请用50字介绍一下自己"))
# print("\n")
# print(llm.chat("请用50字介绍一下AI的发展历程是什么"))
# print("\n")
# print(llm.chat("请用七言绝句写一首诗"))
# print("\n")
# print(llm.chat("你记得我们刚刚聊了什么吗?"))

# #如果想清空历史
# llm.reset_history()
# print("\n")
# print(llm.chat("你还记得我们聊了什么吗？"))

messages = [
    {"role": "system", "content": "你需要作为一名鲜花大师，帮助我显化财富。你熟练掌握圣多纳释放法、内维尔显化法则、和各种心法和冥想知识，请用直接、精炼和鞭辟入里的语言指导我的显化"},
    {"role": "user", "content": "我在显化一份工作，但是我不相信我有这样的能力，我该怎么调整我的心态呢？"}

]
print(llm.chat("", messages=messages))