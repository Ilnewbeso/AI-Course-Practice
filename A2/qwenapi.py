# import os
# from typing import List, Dict, Optional
# import requests
# import json
# from functools import lru_cache
# from dotenv import load_dotenv

# # 加载环境变量
# load_dotenv("../.env")

# # 定义一个基类 BaseLLM，包含一个缓存的 chat 方法
# # 该方法使用 lru_cache 装饰器进行缓存
# class BaseLLM:
#     @lru_cache(maxsize=1024)
#     def chat(self, text: str) -> str:
#         return self._chat(text)
    
#     def _chat(self, text: str) -> str:
#         raise NotImplementedError("子类必须实现 _chat 方法")


# class QwenLLM(BaseLLM):
#     """
#     通义千问 API 调用类
#     支持 system_prompt 初始化参数
#     """
#     def __init__(self, model: str = "qwen-turbo", system_prompt: Optional[str] = None):
#         self.api_key = os.getenv("QWEN_API_KEY")
#         self.model = model
#         self.system_prompt = system_prompt  # 存储系统提示
#         self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        
#         if not self.api_key:
#             raise ValueError("请设置 QWEN_API_KEY 环境变量")

#     def _chat(self, text: str, messages: Optional[List[Dict]] = None) -> str:
#         try:
#             # 初始化消息列表
#             if not messages:
#                 messages = []
                
#                 # 添加系统提示（如果有）
#                 if self.system_prompt:
#                     messages.append({"role": "system", "content": self.system_prompt})
                
#                 # 添加用户消息
#                 messages.append({"role": "user", "content": text})
            
#             headers = {
#                 "Authorization": f"Bearer {self.api_key}",
#                 "Content-Type": "application/json",
#             }

#             payload = {
#                 "model": self.model,
#                 "input": {
#                     "messages": messages
#                 },
#                 "parameters": {
#                     "temperature": 0.7,
#                     "max_tokens": 1000,
#                     "top_p": 0.8,
#                     "repetition_penalty": 1.1
#                 }
#             }

#             response = requests.post(
#                 self.base_url,
#                 headers=headers,
#                 json=payload,
#                 timeout=30
#             )

#             response.raise_for_status()
#             result = response.json()
            
#             # 检查响应状态
#             if result.get("output") and result["output"].get("text"):
#                 return result["output"]["text"].strip()
#             else:
#                 return f"API响应格式错误: {result}"
        
#         except requests.exceptions.RequestException as e:
#             return f"网络请求错误: {str(e)}"
#         except KeyError as e:
#             return f"响应解析错误: {str(e)}"
#         except Exception as e:
#             return f"API调用错误: {str(e)}"


# # 测试代码
# if __name__ == "__main__":
#     # 使用示例
#     try:
#         # 创建通义千问实例
#         qwen = QwenLLM(
#             model="qwen-turbo", 
#             system_prompt="你是一个友好的AI助手，请用简洁明了的方式回答问题。"
#         )
        
#         # 测试对话
#         print("=== 通义千问API测试 ===")
#         test_questions = [
#             "你好，介绍一下自己",
#             "什么是人工智能？",
#             "用Python写一个Hello World程序"
#         ]
        
#         for question in test_questions:
#             print(f"\n用户: {question}")
#             response = qwen.chat(question)
#             print(f"助手: {response}")
            
#     except Exception as e:
#         print(f"测试失败: {e}")
#         print("\n请检查以下事项:")
#         print("1. 是否正确设置了 QWEN_API_KEY 环境变量")
#         print("2. 是否有网络连接")
#         print("3. API密钥是否有效")



















import os
from typing import List, Dict, Optional
import requests
import json
from functools import lru_cache
from dotenv import load_dotenv
import time

# 加载环境变量
load_dotenv("../.env")

# 基类保持不变
class BaseLLM:
    @lru_cache(maxsize=1024)
    def chat(self, text: str) -> str:
        return self._chat(text)
    
    def _chat(self, text: str) -> str:
        raise NotImplementedError("子类必须实现 _chat 方法")


class QwenLLM(BaseLLM):
    """
    通义千问 API 调用类
    """
    def __init__(self, model: str = "qwen-turbo", system_prompt: Optional[str] = None):
        self.api_key = os.getenv("QWEN_API_KEY")
        self.model = model
        self.system_prompt = system_prompt
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        
        if not self.api_key:
            raise ValueError("请设置 QWEN_API_KEY 环境变量")

    def _chat(self, text: str, messages: Optional[List[Dict]] = None) -> str:
        """
        注意：这里修改了方法签名，支持传入完整的消息历史
        这是为了支持多轮对话的关键改动
        """
        try:
            # 如果没有传入消息历史，就创建新的
            if not messages:
                messages = []
                if self.system_prompt:
                    messages.append({"role": "system", "content": self.system_prompt})
                messages.append({"role": "user", "content": text})
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": self.model,
                "input": {
                    "messages": messages
                },
                "parameters": {
                    "temperature": 0.7,
                    "max_tokens": 1000,
                    "top_p": 0.8,
                    "repetition_penalty": 1.1
                }
            }

            response = requests.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()
            
            if result.get("output") and result["output"].get("text"):
                return result["output"]["text"].strip()
            else:
                return f"API响应格式错误: {result}"
        
        except requests.exceptions.RequestException as e:
            return f"网络请求错误: {str(e)}"
        except KeyError as e:
            return f"响应解析错误: {str(e)}"
        except Exception as e:
            return f"API调用错误: {str(e)}"


class ChatBot:
    """
    聊天机器人类 - 这是我们的核心类
    负责管理对话历史和用户交互
    """
    
    def __init__(self, system_prompt: Optional[str] = None):
        """
        初始化聊天机器人
        
        为什么要这样设计？
        1. 创建AI实例 - 这是我们的"大脑"
        2. 初始化对话历史 - 这是我们的"记忆"
        3. 设置系统提示 - 这是AI的"人格设定"
        """
        # 创建AI实例
        self.llm = QwenLLM(system_prompt=system_prompt)
        
        # 初始化对话历史 - 这个很重要！
        self.conversation_history = []
        
        # 如果有系统提示，先加到历史里
        if system_prompt:
            self.conversation_history.append({
                "role": "system", 
                "content": system_prompt
            })
        
        print("🤖 聊天机器人已启动！")
        print("💡 提示：输入 'quit'、'exit' 或 '退出' 可以结束对话")
        print("=" * 50)
    
    def add_message(self, role: str, content: str):
        """
        添加消息到对话历史
        
        为什么需要这个方法？
        - 保持对话历史的一致性
        - 方便后续扩展（比如保存对话记录）
        - 代码更清晰，职责分明
        """
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def get_ai_response(self, user_input: str) -> str:
        """
        获取AI回答
        
        这里是核心逻辑：
        1. 把用户输入加到历史里
        2. 把完整的对话历史发给AI
        3. 把AI回答也加到历史里
        4. 返回AI回答
        """
        try:
            # 1. 添加用户消息到历史
            self.add_message("user", user_input)
            
            # 2. 调用AI，传入完整的对话历史
            # 注意：这里我们传入了整个conversation_history
            ai_response = self.llm._chat("", messages=self.conversation_history)
            
            # 3. 添加AI回答到历史
            self.add_message("assistant", ai_response)
            
            return ai_response
            
        except Exception as e:
            error_msg = f"获取AI回答时出错: {str(e)}"
            print(f"❌ {error_msg}")
            return "抱歉，我现在无法回答您的问题，请稍后再试。"
    
    def display_welcome(self):
        """
        显示欢迎信息
        
        为什么要单独写这个方法？
        - 让代码更整洁
        - 方便修改欢迎信息
        - 符合单一职责原则
        """
        print("🎉 欢迎使用智能聊天助手！")
        print("我可以回答各种问题，和您进行自然对话。")
        print()
    
    def is_quit_command(self, user_input: str) -> bool:
        """
        检查是否是退出指令
        
        为什么要单独写这个方法？
        - 支持多种退出方式（中英文）
        - 方便后续添加更多退出指令
        - 让主循环代码更清晰
        """
        quit_commands = ['quit', 'exit', '退出', 'bye', '再见', 'q']
        return user_input.lower().strip() in quit_commands
    
    def start_chat(self):
        """
        开始聊天 - 这是主要的交互循环
        
        这里用了什么设计思路？
        1. 无限循环 - 让程序持续运行
        2. 异常处理 - 防止程序崩溃
        3. 用户友好 - 清晰的提示和格式化输出
        """
        self.display_welcome()
        
        while True:  # 无限循环，直到用户主动退出
            try:
                # 获取用户输入
                print("\n" + "="*30)
                user_input = input("💭 您: ").strip()
                
                # 检查是否为空输入
                if not user_input:
                    print("🤔 请输入一些内容哦~")
                    continue
                
                # 检查是否要退出
                if self.is_quit_command(user_input):
                    print("🤖 再见！感谢您的使用~")
                    break
                
                # 显示"思考中"提示
                print("🤖 AI正在思考中...")
                
                # 获取AI回答
                start_time = time.time()
                ai_response = self.get_ai_response(user_input)
                end_time = time.time()
                
                # 显示AI回答和响应时间
                print(f"🤖 助手: {ai_response}")
                print(f"⏱️  响应时间: {end_time - start_time:.2f}秒")
                
            except KeyboardInterrupt:
                # 处理Ctrl+C中断
                print("\n\n🤖 检测到中断信号，正在退出...")
                break
            except Exception as e:
                # 处理意外错误
                print(f"❌ 程序出错: {str(e)}")
                print("💡 您可以继续使用，或输入 'quit' 退出")
    
    def show_history(self):
        """
        显示对话历史 - 这是一个额外的功能
        
        为什么要加这个功能？
        - 用户可以查看之前的对话
        - 方便调试
        - 提升用户体验
        """
        print("\n📜 对话历史:")
        print("="*50)
        for i, msg in enumerate(self.conversation_history):
            role_name = {
                "system": "🔧 系统",
                "user": "💭 用户", 
                "assistant": "🤖 助手"
            }.get(msg["role"], msg["role"])
            
            print(f"{i+1}. {role_name}: {msg['content']}")
        print("="*50)


# 主程序入口
if __name__ == "__main__":
    try:
        # 创建聊天机器人实例
        # 这里可以自定义系统提示词
        system_prompt = """你是一个友好、有用的AI助手。请用温暖、自然的语气与用户对话。
        尽量给出有帮助的回答，如果不确定答案，请诚实地告诉用户。"""
        
        chatbot = ChatBot(system_prompt=system_prompt)
        
        # 开始聊天
        chatbot.start_chat()
        
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        print("💡 请检查:")
        print("1. 是否正确设置了 QWEN_API_KEY 环境变量")
        print("2. 是否有网络连接")
        print("3. API密钥是否有效")