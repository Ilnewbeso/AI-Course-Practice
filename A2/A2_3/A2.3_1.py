import os
import requests
import json
from dotenv import load_dotenv

load_dotenv("../.env")

# 导入 lru_cache 装饰器，用于缓存函数的返回值，避免重复计算
from functools import lru_cache

# 定义一个基础的模型类 BaseLLM
class BaseLLM:
    # 使用 lru_cache 装饰器，设置缓存大小为 1024，缓存函数 chat 的返回值
    @lru_cache(maxsize=1024)
    def chat(self, text):
        # 调用内部函数 _chat 处理传入的文本
        return self._chat(text)
    
    # 定义一个内部函数 _chat，用于处理文本，需要在子类中实现具体逻辑
    def _chat(self, text):
        # 抛出 NotImplementedError 异常，提示子类需要实现该方法
        raise NotImplementedError

# 定义 ErnieLLM 类，继承自 BaseLLM
class ErnieLLM(BaseLLM):
    """
    百度文心一言 ERNIE-Bot 参考文档：https://cloud.baidu.com/doc/WENXINWORKSHOP/s/clntwmv7t
    """
    def __init__(self):
        self.key = self.key = os.getenv("BAIDU_WENXIN_HEADER_KEY")
        self.url = "https://qianfan.baidubce.com/v2/chat/completions"

    def _chat(self, text, messages=[]):
        """
        使用 ERNIE 生成回复
        """

        headers = {"Content-Type": "application/json"}

        # 构建请求体 payload，包括用户消息
        if not messages:
            # 如果没有历史消息，则将用户输入作为第一条消息
            messages = [{"role": "user", "content": text}]

        payload = json.dumps ({
            "model":"ernie-3.5-8k",
            "messages": messages
        })
        headers ={
            'Content-Type':'application/json',
            'Authorization':self.key
        }

        # 发送 POST 请求给 ERNIE，并获取回复结果
        response = requests.request("POST", self.url, headers=headers, data=payload)

        # 返回 ERNIE 生成的回复结果
        return response.json().get("choices")[0].get("message").get("content")

ernie = ErnieLLM()
print(ernie.chat("你好"))


# 导入必要的模块
from sparkdesk_api.core import SparkAPI

# 定义 SparkLLM 类，继承自 BaseLLM
class SparkLLM(BaseLLM):
    def __init__(self):
        # 初始化 SparkAPI 实例，传入环境变量中的 app_id、api_secret、api_key，并指定版本为 2.1
        self.llm = SparkAPI(
            app_id=os.getenv("SPARKDESK_APP_ID"),
            api_secret=os.getenv("SPARKDESK_API_SECRET"),
            api_key=os.getenv("SPARKDESK_API_KEY"),
            version=3.1
        )

    def _chat(self, text):
        # 调用 SparkAPI 实例的 chat 方法进行对话处理
        response = self.llm.chat(text)
        # 返回处理后的回复
        return response

# 导入必要的模块
from openai import OpenAI

# 定义 OpenAILLM 类，继承自 BaseLLM
class OpenAILLM(BaseLLM):
    def __init__(self):
        # 初始化 OpenAI 实例，传入环境变量中的 api_key 和 base_url
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_API_BASE")
        )
        
    # def chat(self, text, messages=[], stops=None):
    #     # 调用 _chat 方法处理对话
    #     return self._chat(text, messages, stops)
        
    def chat(self, text, messages=[], stops=None):
        if not messages:
            # 如果没有历史消息，则将用户输入作为第一条消息
            messages = [{"role": "user", "content": text}]
        
        # 使用固定的 engine 发送对话请求，并获取回复结果
        response = self.client.chat.completions.create(model="gpt-3.5-turbo-0125",messages=messages,stream=False,stop=stops)
        
        # 返回回复内容
        return response.choices[0].message.content