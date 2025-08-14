import gradio as gr
import requests
import json
import os
from typing import List, Tuple
import traceback

from dotenv import load_dotenv
load_dotenv("D:\AIMaster\.env")  # 加载环境变量

class QwenChatBot:
    # 类的构造函数（初始化方法）
    def __init__(self):
        self.api_key = os.getenv("QWEN_API_KEY")
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.headers = { # 设置请求头信息（HTTP Headers）
            "Authorization": f"Bearer {self.api_key}", # 认证信息
            "Content-Type": "application/json" # 请求内容类型为 JSON
        }

    def chat(self, message: str, history: List[List[str]]) -> Tuple[str, List[List[str]]]:
        """
        chat方法：处理用户消息并返回回复
        参数:
        - message: 用户输入的消息
        - history: 聊天历史记录，格式为 List[List[str]]，每个子列表包含用户消息和模型回复
                   是一个二维列表，如：[["你好", "你好呀"], ["你叫什么", "我是Qwen"]]
        返回: 一个元组， 第一个元素是空字符串（用于Gradio的输出），第二个元素是更新后的聊天历史记录
        """
        loading_history = history.copy() # 复制原始对话历史，使用 .copy() 避免修改原始 history 对象（防止副作用）
        loading_history.append([message, "思考中..."]) # 在复制的对话历史末尾添加一条临时信息，用于前端界面显示“正在思考中”的占位符

        # 构建消息列表，包含用户和助手的对话
        messages = []
        for h in history:
            # 检查每条记录是否包含用户和助手的对话（至少两个元素）
            if len(h) >= 2:
                messages.append({"role": "user", "content": h[0]})
                messages.append({"role": "assistant", "content": h[1]})

        # 添加当前用户消息到消息列表
        messages.append({"role": "user", "content": message})

        payload = { # payload是要发送给 API 的 JSON 数据
            "model": "qwen-turbo",
            "input": {"messages": messages}, # 输入部分，使用我们之前构建的 messages 列表
            "parameters": {
                "temperature": 0.7, # 控制生成文本的随机性，数值越小越确定
                "top_p": 0.9, # 控制生成文本的多样性，数值越大越多样
                "max_tokens": 1024 # 限制生成文本的最大长度，单位是 token
            }
        }

            # 发送 POST 请求到 API
            # 使用 requests 库发送 POST 请求，包含 headers 和 payload
            # 向 self.api_url 发送数据
        response = requests.post(self.api_url, headers=self.headers, data=json.dumps(payload), timeout=15)
            
        if response.status_code == 200: # 如果 HTTP 状态码是 200，表示请求成功
            result = response.json()
            if "output" in result and "text" in result["output"]:
                reply = result["output"]["text"]
                # 将用户消息和模型回复添加到历史记录中
                history.append([message, reply])
                return "", history
            else:
                error_msg = f"API响应格式错误: {result}"
                history.append([message, reply])
                return "", history
        else:
            error_msg = f"API调用失败(状态码: {response.status_code}): {str(response.text)}"
            history.append([message, error_msg])
            return "", history

# chatbot = QwenChatBot()
# response = chatbot.chat("李白最出名的诗句是什么？", [])
# print(f"模型回复: {response}")  # 打印模型的回复内容

def create_interface():
    print("创建Gradio界面...")

    chatbot = QwenChatBot()  # 创建 QwenChatBot 实例

    # 创建页面
    with gr.Blocks(
        title="Qwen Chatbot",
        theme=gr.themes.Default()
    ) as demo:

        gr.Markdown("# Qwen Chatbot")

        with gr.Row():
            with gr.Column(scale=8):
                chatbot_display = gr.Chatbot(
                    label="聊天记录",
                    height=600,
                    type='messages',
                    show_copy_button=True
                )

                with gr.Row():
                    msg_input = gr.Textbox(
                        placeholder="输入消息...",
                        label="消息输入",
                        lines=2,
                        scale=8
                    )
                    send_btn = gr.Button("发送", variant="primary", scale=2)
                
                with gr.Row():
                    clear_btn = gr.Button("清空聊天记录", variant="secondary", scale=2)
                    
        def chat_wrapper(message: str, history):
            old_history = []
            if history:
                for msg in history:
                    if isinstance(msg, dict):
                        if msg.get("role") == "user":
                            user_msg = msg.get("content", "")
                            assistant_msg = ''
                            idx = history.index(msg)
                            if idx + 1 < len(history) and history[idx + 1].get('role') == 'assistamt':
                                assistant_msg = history[idx + 1].get('content', '')
                            old_history.append([user_msg, assistant_msg])

            _, updated_history = chatbot.chat(message, old_history)

            new_history = []
            for user_msg, assistant_msg in updated_history:
                new_history.append({'role': 'user', "content": user_msg})
                new_history.append({"role": "assistant", "content": assistant_msg})

            return "", new_history
        
        def send_message(message, history):
            if message.strip():
                return chat_wrapper(message, history)
            return message, history
        
        def clear_chat():
            return "", []
        
        send_btn.click(
            send_message,
            inputs=[msg_input, chatbot_display],
            outputs=[msg_input, chatbot_display]
        )

        msg_input.submit(
            send_message,
            inputs=[msg_input, chatbot_display],
            outputs=[msg_input, chatbot_display]
        )

        clear_btn.click(
            clear_chat,
            outputs=[msg_input, chatbot_display]
        )

    return demo

def main():
    demo = create_interface()

    print("页面创建成功")
    print("启动Web服务器")

    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        debug=True,
        show_error=True,
        inbrowser=True,
        prevent_thread_lock=False,
        quiet=False
    )

if __name__ == "__main__":
    main()

