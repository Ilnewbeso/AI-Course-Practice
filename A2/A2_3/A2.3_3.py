import os
from typing import List, Dict
import requests
import json
from sparkdesk_api.core import SparkAPI
import openai
from dotenv import load_dotenv
load_dotenv("../.env")
from functools import lru_cache
from typing import List, Dict, Optional

# 定义一个基类 BaseLLM，包含一个缓存的 chat 方法
# 该方法使用 lru_cache 装饰器进行缓存
class BaseLLM:
    @lru_cache(maxsize=1024)
    def chat(self, text: str) -> str:
        return self._chat(text)
    
    def _chat(self, text: str) -> str:
        raise NotImplementedError("子类必须实现 _chat 方法")

class DeepSeekLLM(BaseLLM):
    """
    DeepSeek API 调用类
    支持 system_prompt 初始化参数
    """
    def __init__(self, model: str = "deepseek-chat", system_prompt: Optional[str] = None):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.model = model
        self.system_prompt = system_prompt  # 存储系统提示
        self.base_url = "https://api.deepseek.com/v1"
        
        if not self.api_key:
            raise ValueError("请设置 DEEPSEEK_API_KEY 环境变量")

    def _chat(self, text: str, messages: Optional[List[Dict]] = None) -> str:
        try:
            # 初始化消息列表
            if not messages:
                messages = []
                
                # 添加系统提示（如果有）
                if self.system_prompt:
                    messages.append({"role": "system", "content": self.system_prompt})
                
                # 添加用户消息
                messages.append({"role": "user", "content": text})
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1000,
            }

            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )

            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        
        except Exception as e:
            return f"API调用错误: {str(e)}"

# 定义 ErnieLLM 类，继承自 BaseLLM
class ErnieLLM(BaseLLM):
    """
    百度文心一言 ERNIE-Bot 参考文档：https://cloud.baidu.com/doc/WENXINWORKSHOP/s/clntwmv7t
    """
    def __init__(self):
        # 从环境变量中获取百度文心应用的 API_KEY 和 SECRET_KEY
        self.API_KEY = os.getenv("BAIDU_WENXIN_APP_KEY")
        self.SECRET_KEY = os.getenv("BAIDU_WENXIN_SECRET_KEY")
        # 获取访问令牌（Access Token）
        self.ACCESS_TOKEN = self.get_access_token()

    def get_access_token(self):
        """
        使用 AK，SK 生成鉴权签名（Access Token）
        :return: access_token，或是None(如果错误)
        """
        # 请求获取 Access Token 的 URL
        url = "https://aip.baidubce.com/oauth/2.0/token"
        # 请求参数，包括 grant_type、client_id 和 client_secret
        params = {
            "grant_type": "client_credentials",
            "client_id": self.API_KEY,
            "client_secret": self.SECRET_KEY,
        }

        access_token = str(requests.post(url, params=params).json().get("access_token"))
        # 发送 POST 请求获取 Access Token，并转换为字符串返回
        return access_token

    def _chat(self, text, messages=[]):
        """
        使用 ERNIE 生成回复
        """
        # 构建请求 ERNIE 生成回复的 URL，包括 Access Token
        url = (
            "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions?access_token="
            + self.ACCESS_TOKEN
        )
        headers = {"Content-Type": "application/json"}

        # 构建请求体 payload，包括用户消息
        if not messages:
            # 如果没有历史消息，则将用户输入作为第一条消息
            messages = [{"role": "user", "content": text}]

        payload = json.dumps({"messages": messages})
        # headers = {"Content-Type": "application/json"}

        # 发送 POST 请求给 ERNIE，并获取回复结果
        response = requests.request("POST", url, headers=headers, data=payload)

        # 返回 ERNIE 生成的回复结果
        return response.json()["result"]
    

# from openai import OpenAI  # 新版本导入方式
# 定义 OpenAILLM 类，继承自 BaseLLM
# class OpenAILLM(BaseLLM):
#     """
#     OpenAI GPT 模型类 (适配openai>=1.0.0)
#     """
#     def __init__(self, model: str = "gpt-3.5-turbo"):
#         self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  # 新版本客户端初始化
#         self.model = model

#     def _chat(self, text: str, messages: List[Dict] = None) -> str:
#         try:
#             if not messages:
#                 messages = [{"role": "user", "content": text}]
            
#             # 新版本调用方式
#             response = self.client.chat.completions.create(
#                 model=self.model,
#                 messages=messages,
#                 temperature=0.7,
#                 max_tokens=1000
#             )
            
#             return response.choices[0].message.content.strip()
        
#         except Exception as e:
#             return f"OpenAI API调用出错: {str(e)}"


# openai_bot = OpenAILLM(model="gpt-3.5-turbo")
# response_openai = openai_bot.chat("请用200字介绍人工智能")
# print(response_openai)


# 使用chat方法(继承自BaseLLM，带有缓存功能)
ernie_bot = ErnieLLM()
response_ernie = ernie_bot.chat("请用200字介绍人工智能")
print("ErnieBot:")
print(response_ernie)

# 初始化 DeepSeek
deepseek_llm = DeepSeekLLM(model="deepseek-chat")
# 示例1：单次调用
response_deepseek = deepseek_llm.chat("请用200字介绍人工智能")
print("DeepSeek:")
print(response_deepseek)

# 示例2：带系统prompt初始化
system_prompt = "你是一个AI助手，请用中文回答所有问题"
deepseek_with_system = DeepSeekLLM(system_prompt=system_prompt)
response_2_1 = deepseek_with_system.chat("请你写一首带有“深度学习”字样的诗")
print("ErnieBot:")
print(response_2_1)

response_2_2 = ernie_bot.chat("请你写一首带有“深度学习”字样的诗")
print("DeepSeek:")
print(response_2_2)

prompt = "如何提高深度学习模型的训练效率？请给出5条建议"
response_3_1 = deepseek_with_system.chat(prompt)
response_3_2 = ernie_bot.chat(prompt)
print("ErnieBot:")
print(response_3_2)
print("DeepSeek:")
print(response_3_1)



# # 示例3：多轮对话
# messages = [
#     {"role": "user", "content": "什么是神经网络"},
#     {"role": "assistant", "content": "神经网络是模仿人脑..."}
# ]
# # 继续对话
# new_user_input = "能举个例子吗？"
# response = llm_with_system._chat(new_user_input, messages=messages)  # 直接调用_chat处理多轮对话
# print(response)