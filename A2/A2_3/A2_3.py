import os
import requests
import json
from sparkdesk_api.core import SparkAPI
from openai import OpenAI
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
    
print(os.getenv("OPENAI_API_KEY"))
print(os.getenv("OPENAI_API_BASE"))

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
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo-0125",
            messages=messages,
            stream=False,
            stop=stops,
        )
        # 返回回复内容
        return response.choices[0].message.content

# # 导入必要的模块
# import openai

# # 定义 OneApiLLM 类，继承自 BaseLLM
# class OneApiLLM():
#     def __init__(self):
#         # 设置 openai 的 api_key 和 api_base
#         openai.api_key = os.getenv("ONEAPI_API_KEY")
#         openai.api_base = os.getenv("ONEAPI_API_BASE")

#     def _chat(self, text, stops=None):
#         # 发送对话请求并获取回复结果
#         response = openai.ChatCompletion.create(
#             # 指定使用的模型为 chatglm3-6b
#             model="chatglm3-6b",
#             messages=[
#                 {"role": "user", "content": text},
#             ],
#             stream=False,
#             stops=stops
#         )
#         # 返回回复内容
#         return response.choices[0].message.content

from markdown_it import MarkdownIt
from IPython.display import display, HTML

# 创建 MarkdownIt 实例，配置为支持换行和 HTML 标签，并启用表格功能
md = MarkdownIt('commonmark', {'breaks': True, 'html': True}).enable('table')

def markdown_to_html(markdown_source):
    """
    将 Markdown 转换为 HTML 并显示
    """
    # 将输入的 Markdown 转换为 HTML
    html = md.render(markdown_source)
    # 在输出中显示转换后的 HTML
    display(HTML(html))

ernie_bot = ErnieLLM()
spark_bot = SparkLLM()
openai_bot = OpenAILLM()

res = spark_bot.chat("你是一名专业的计算机老师，请告诉我如何学习python，回答时请将要点加粗表达出来")

openai_bot.chat("你好")

print(res)

markdown_to_html(res)

#prompt_1 = "天空真的"
prompt_1 = "鲁迅是一个"
print("Ernie:")
markdown_to_html(ernie_bot.chat(prompt_1))
print("Spark:")
markdown_to_html(spark_bot.chat(prompt_1))
print("OpenAI:")
markdown_to_html(openai_bot.chat(prompt_1))

# 续写
# 直接续写下面的句子，不要重复开头的句子
# 鲁迅是一个

prompt_1_1 = """直接续写下面的句子，不要重复开头的句子
鲁迅是一个
"""
display(HTML("<h3>Ernie:</h3>"))
markdown_to_html(ernie_bot.chat(prompt_1_1))
display(HTML("<h3>Spark:</h3>"))
markdown_to_html(spark_bot.chat(prompt_1_1))
display(HTML("<h3>OpenAI:</h3>"))
markdown_to_html(openai_bot.chat(prompt_1_1))

prompt_1_2 = """
鲁迅是一个什么样的人
"""
display(HTML("<h3>Ernie:</h3>"))
markdown_to_html(ernie_bot.chat(prompt_1_2))
display(HTML("<h3>Spark:</h3>"))
markdown_to_html(spark_bot.chat(prompt_1_2))
display(HTML("<h3>OpenAI:</h3>"))
markdown_to_html(openai_bot.chat(prompt_1_2))

prompt_2 = """
帮我写一个Python快速排序函数，不要用递归的方式
"""

display(HTML("<h3>Ernie:</h3>"))
markdown_to_html(ernie_bot.chat(prompt_2))
display(HTML("<h3>Spark:</h3>"))
markdown_to_html(spark_bot.chat(prompt_2))
display(HTML("<h3>OpenAI:</h3>"))
markdown_to_html(openai_bot.chat(prompt_2))

# 问答类型的prompt，一般是以问句的形式表达的，例如问某个问题，这种 prompt 的优势是接近人类对话的形式，并且通常在大语言模型的训练数据中有很好的覆盖，因此这种 prompt 模板的效果会好于单纯的指令类型的 prompt （针对一些比较复杂的场景）
# 问：Python快速排序函数的时间复杂度是多少？
# 答：
prompt_3 = """
问：Python快速排序函数的时间复杂度是多少？并一步一步解释为什么
答：
"""

display(HTML("<h3>Ernie:</h3>"))
markdown_to_html(ernie_bot.chat(prompt_3))
display(HTML("<h3>Spark:</h3>"))
markdown_to_html(spark_bot.chat(prompt_3))
display(HTML("<h3>OpenAI:</h3>"))
markdown_to_html(openai_bot.chat(prompt_3))


import os
from dotenv import load_dotenv
load_dotenv('../.env')
from openai import OpenAI
from functools import lru_cache

# 基类LLM，用于实现通用的接口方法
class BaseLLM:
    @lru_cache(maxsize=1024)
    def chat(self, text):
        return self._chat(text)

    # 虚方法，子类需要实现这个方法
    def _chat(self, text):
        raise NotImplementedError

# OpenAI LLM类，具体实现了与OpenAI API的交互
class OpenAILLM(BaseLLM):
    # 初始化方法，接收模型名称作为参数
    def __init__(self, model_name):
        # 初始化OpenAI客户端，并设置API密钥和基础URL
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_API_BASE")
        )
        # 保存模型名称
        self.model_name = model_name
        # 初始化对话历史列表
        self.conversation_history = []

    # 将文本转换为prompt
    def convert_text_to_prompt(self, instr, target):
        return instr.format(target)

    # 重载__call__魔法方法，使得实例可以直接调用以调用chat方法
    def __call__(self, text):
        return self.chat(text)

    # 主要的聊天方法，接收文本、温度、对话历史和停止条件作为参数
    def chat(self, text, temperature=0, messages=[], stops=None):
        return self._chat(text, temperature, messages, stops)

    # 实现聊天方法，与上面的主聊天方法的区别在于此方法用于内部调用，不需要处理参数
    def _chat(self, text, temperature, messages=[], stops=None):
        # 如果没有提供对话历史，则将当前文本作为用户输入添加到对话历史中
        if not messages:
            messages = [{"role": "user", "content": text}]
        print(f"开始请求模型{self.model_name}")

        # 发送请求并获取响应
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            stream=False,
            stop=stops,
            temperature=temperature,
        )

        # 返回模型的回答
        return response.choices[0].message.content

    # 使用对话历史的聊天方法
    def history_chat(self, text, messages=[], stops=None):
        # 将当前文本作为用户输入添加到对话历史中
        self.conversation_history.append({"role": "user", "content": text})

        # 创建请求
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=self.conversation_history,  # 传递完整的对话历史
            stream=False,
        )

        # 将模型的回答添加到对话历史中
        answer = response.choices[0].message.content
        self.conversation_history.append({"role": "assistant", "content": answer})

        # 返回模型的回答
        return answer
# 实例化OpenAI LLM类，分别用于调用gpt-4和gpt-3.5-turbo模型
gpt_4 = OpenAILLM("deepseek-coder")
gpt_3_5_turbo = OpenAILLM("deepseek-chat")