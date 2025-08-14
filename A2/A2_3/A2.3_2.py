import os
import requests
import json
from functools import lru_cache
from dotenv import load_dotenv
from sparkdesk_api.core import SparkAPI

load_dotenv('D:\AIMaster\.env')

class BaseLLM:
    def chat(self, text, messages=None):
        return self._chat(text, messages=messages)
    def _chat(self, text, messages=None):
        raise NotImplementedError

class DeepseekLLM(BaseLLM):
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
    def _chat(self, text, messages=None):
        if not self.api_key:
            return "[DeepSeek] API KEY未设置"
        if not messages:
            messages = [{"role": "user", "content": text}]
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "deepseek-chat",
            "messages": messages,
            "temperature": 0.7
        }
        try:
            resp = requests.post(self.api_url, headers=headers, data=json.dumps(payload), timeout=20)
            res_json = resp.json()
            if "choices" in res_json and res_json["choices"]:
                return res_json["choices"][0]["message"]["content"]
            return f"[DeepSeek] API Error: {res_json}"
        except Exception as e:
            return f"[DeepSeek] Exception: {e}"

class ErnieLLM(BaseLLM):
    def __init__(self):
        self.API_KEY = os.getenv("BAIDU_WENXIN_APP_KEY")
        self.SECRET_KEY = os.getenv("BAIDU_WENXIN_SECRET_KEY")
        self.ACCESS_TOKEN = self.get_access_token()
    def get_access_token(self):
        if not self.API_KEY or not self.SECRET_KEY:
            return None
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.API_KEY,
            "client_secret": self.SECRET_KEY,
        }
        try:
            resp = requests.post(url, params=params, timeout=10)
            return resp.json().get("access_token")
        except Exception:
            return None
    def _chat(self, text, messages=None):
        if not self.ACCESS_TOKEN:
            return "[ERNIE] API KEY/SECRET未设置或获取token失败"
        url = (
            "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions?access_token="
            + self.ACCESS_TOKEN
        )
        headers = {"Content-Type": "application/json"}
        if not messages:
            messages = [{"role": "user", "content": text}]
        payload = json.dumps({"messages": messages})
        try:
            resp = requests.post(url, headers=headers, data=payload, timeout=20)
            res_json = resp.json()
            if "result" in res_json:
                return res_json["result"]
            return f"[ERNIE] API Error: {res_json}"
        except Exception as e:
            return f"[ERNIE] Exception: {e}"

class SparkLLM(BaseLLM):
    def __init__(self):
        self.app_id = os.getenv("SPARKDESK_APP_ID")
        self.api_key = os.getenv("SPARKDESK_API_SECRET")
        self.api_secret = os.getenv("SPARKDESK_API_KEY")
        if not (self.app_id and self.api_key and self.api_secret):
            self.valid = False
            return
        self.spark = SparkAPI(app_id=self.app_id, api_key=self.api_key, api_secret=self.api_secret)
        self.valid = True
    def _chat(self, text, messages=None):
        if not getattr(self, 'valid', True):
            return "[Spark] API KEY/SECRET/APP_ID未设置或未安装sparkdesk_api"
        try:
            result = self.spark.chat(text)
            if result is None:
                return "[Spark] API Error: 返回结果为None"
            return result
        except Exception as e:
            return f"[Spark] Exception: {e}"

class QwenLLM(BaseLLM):
    def __init__(self):
        self.api_key = os.getenv("QWEN_API_KEY")
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    def _chat(self, text, messages=None):
        if not self.api_key:
            return "[Qwen] API KEY未设置"
        if not messages:
            messages = [{"role": "user", "content": text}]
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "qwen-turbo",
            "input": {"messages": messages}
        }
        try:
            resp = requests.post(self.api_url, headers=headers, data=json.dumps(payload), timeout=20)
            res_json = resp.json()
            if "output" in res_json and "text" in res_json["output"]:
                return res_json["output"]["text"]
            return f"[Qwen] API Error: {res_json}"
        except Exception as e:
            return f"[Qwen] Exception: {e}"

if __name__ == "__main__":
    
    # 直接提问或直接写提示词
    # question = "AI发展历程简述,50字左右"
    # print("\nDeepSeek:")
    # print(DeepseekLLM().chat(question))
    # print("\n文心一言（ERNIE）:")
    # print(ErnieLLM().chat(question))
    # # print("\n讯飞星火（Spark）:")
    # # print(SparkLLM().chat(question))
    # print("\n通义千问（Qwen）:")
    # print(QwenLLM().chat(question))

    # prompt = "请用文言文来写"
    # full_question = prompt + question
    # print("\nDeepSeek:")
    # print(DeepseekLLM().chat(full_question))
    # print("\n文心一言（ERNIE）:")
    # print(ErnieLLM().chat(full_question))
    # # print("\n讯飞星火（Spark）:")
    # # print(SparkLLM().chat(full_question))
    # print("\n通义千问（Qwen）:")
    # print(QwenLLM().chat(full_question))

    messages = [
        {"role": "system", "content": "你是一个专业的AI讲解员，请用简明扼要的语言回答用户问题。"},
        {"role": "user", "content": "AI发展历程简述,200字左右"}
    ]
    print(DeepseekLLM().chat("", messages=messages))

