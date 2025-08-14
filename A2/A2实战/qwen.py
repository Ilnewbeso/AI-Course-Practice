import gradio as gr
import requests
import json
import os
from typing import List, Tuple
from dotenv import load_dotenv

# 加载环境变量
load_dotenv("D:\AIMaster\.env")

class QwenChatBot:
    def __init__(self):
        self.api_key = os.getenv('QWEN_API_KEY')
        if not self.api_key:
            raise ValueError("请设置 QWEN_API_KEY 环境变量")
        
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def chat(self, message: str, history: List[List[str]]) -> Tuple[str, List[List[str]]]:
        """处理聊天消息"""
        # 添加加载提示
        loading_history = history.copy()
        loading_history.append([message, "🤔 思考中..."])
        try:
            # 构建消息历史
            messages = []
            for h in history:
                if len(h) >= 2:
                    messages.append({"role": "user", "content": h[0]})
                    messages.append({"role": "assistant", "content": h[1]})
            
            # 添加当前消息
            messages.append({"role": "user", "content": message})
            
            # 调用API
            payload = {
                "model": "qwen-turbo",
                "input": {
                    "messages": messages
                },
                "parameters": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 1500
                }
            }
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'output' in result and 'text' in result['output']:
                    reply = result['output']['text']
                    history.append([message, reply])
                    return "", history
                else:
                    error_msg = f"API响应格式错误: {result}"
                    history.append([message, error_msg])
                    return "", history
            else:
                error_msg = f"API调用失败 (状态码: {response.status_code}): {response.text}"
                history.append([message, error_msg])
                return "", history
                
        except requests.exceptions.Timeout:
            error_msg = "请求超时，请重试"
            history.append([message, error_msg])
            return "", history
        except requests.exceptions.RequestException as e:
            error_msg = f"网络请求错误: {str(e)}"
            history.append([message, error_msg])
            return "", history
        except Exception as e:
            error_msg = f"处理消息时出错: {str(e)}"
            history.append([message, error_msg])
            return "", history

def create_interface():
    """创建Gradio界面"""
    try:
        print("🚀 正在启动Gradio聊天界面...")
        
        # 初始化聊天机器人
        chatbot = QwenChatBot()
        
        # 创建界面
        with gr.Blocks(
            title="Qwen AI 聊天助手",
            theme=gr.themes.Soft(),
            css="""
            .gradio-container {
                max-width: 2000px !important;
                margin: 0 auto !important;
            }
            """
        ) as demo:
            
            # 标题
            gr.Markdown(
                "# Qwen AI 聊天助手\n"
                "基于通义千问大模型的智能对话系统"
            )
            
            # 聊天界面
            with gr.Row():
                with gr.Column():
                    # 使用新的 type='messages' 格式
                    chatbot_display = gr.Chatbot(
                        label="对话历史",
                        height=600,
                        type='messages',  # 使用新格式
                        show_copy_button=True,
                        show_share_button=False
                    )
                    
                    # 输入区域
                    with gr.Row():
                        msg_input = gr.Textbox(
                            placeholder="请输入您的问题...",
                            label="消息输入",
                            lines=2,
                            scale=4
                        )
                        send_btn = gr.Button("发送", variant="primary", scale=1)
                    
                    # 控制按钮
                    with gr.Row():
                        clear_btn = gr.Button("清空对话", variant="secondary")
                        retry_btn = gr.Button("重新生成", variant="secondary")
            
            # 使用说明
            with gr.Accordion("使用说明", open=False):
                gr.Markdown("""
                ### 功能特点
                - 智能对话：基于通义千问模型，支持多轮对话
                - 上下文理解：自动记忆对话历史，保持上下文连贯
                - 实时响应：快速生成回复，流畅的交互体验
                - 功能：支持问答、创作、分析、编程等多种任务
                
                ### 使用方法
                1. 在输入框中输入您的问题或需求
                2. 点击"发送"按钮或按Enter键发送消息
                3. 等待AI生成回复
                4. 可以继续提问，AI会记住之前的对话内容
                
                ### 注意事项
                - 请确保网络连接正常
                - 如遇到错误，可以尝试重新发送
                - 支持中英文混合输入
                """)
            
            # 修改聊天函数以适配新格式
            def chat_wrapper(message: str, history):
                """包装聊天函数以适配新的消息格式"""
                try:
                    # 将新格式转换为旧格式进行处理
                    old_history = []
                    if history:
                        for msg in history:
                            if isinstance(msg, dict):
                                if msg.get('role') == 'user':
                                    user_msg = msg.get('content', '')
                                    # 寻找对应的assistant回复
                                    assistant_msg = ""
                                    idx = history.index(msg)
                                    if idx + 1 < len(history) and history[idx + 1].get('role') == 'assistant':
                                        assistant_msg = history[idx + 1].get('content', '')
                                    old_history.append([user_msg, assistant_msg])
                    
                    # 调用原始聊天函数
                    _, updated_history = chatbot.chat(message, old_history)
                    
                    # 转换回新格式
                    new_history = []
                    for user_msg, assistant_msg in updated_history:
                        new_history.append({"role": "user", "content": user_msg})
                        new_history.append({"role": "assistant", "content": assistant_msg})
                    
                    return "", new_history
                    
                except Exception as e:
                    error_msg = f"处理消息时出错: {str(e)}"
                    new_history = history or []
                    new_history.extend([
                        {"role": "user", "content": message},
                        {"role": "assistant", "content": error_msg}
                    ])
                    return "", new_history
            
            # 绑定事件
            def send_message(message, history):
                if message.strip():
                    return chat_wrapper(message, history)
                return message, history
            
            def clear_chat():
                return "", []
            
            def retry_last(history):
                if history and len(history) >= 2:
                    # 获取最后一个用户消息
                    last_user_msg = None
                    for i in range(len(history) - 1, -1, -1):
                        if history[i].get('role') == 'user':
                            last_user_msg = history[i].get('content', '')
                            # 移除最后一轮对话
                            history = history[:i]
                            break
                    
                    if last_user_msg:
                        return chat_wrapper(last_user_msg, history)
                
                return "", history
            
            # 事件绑定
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
            
            retry_btn.click(
                retry_last,
                inputs=[chatbot_display],
                outputs=[msg_input, chatbot_display]
            )
        
        return demo
        
    except Exception as e:
        print(f"❌ 创建界面失败: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        # 检查环境
        api_key = os.getenv('QWEN_API_KEY')
        if not api_key:
            print("❌ 错误: 未找到 QWEN_API_KEY 环境变量")
            print("💡 请设置环境变量: set QWEN_API_KEY=your_api_key")
            return
        
        print(f"✅ API Key已配置: {api_key[:10]}...")
        
        # 创建并启动界面
        demo = create_interface()
        
        print("🎉 界面创建成功！")
        print("🌐 启动Web服务器...")
        
        # 启动服务 - 尝试多个端口
        ports_to_try = [7860, 7861, 7862, 7863, 7864, 8080, 8081, 8082]
        
        for port in ports_to_try:
            try:
                print(f"🔄 尝试端口 {port}...")
                demo.launch(
                    server_name="0.0.0.0",  # 改为 0.0.0.0 以避免localhost问题
                    server_port=port,
                    share=False,
                    debug=False,
                    show_error=True,
                    inbrowser=True,
                    prevent_thread_lock=False,
                    quiet=False
                )
                print(f"✅ 成功启动在端口 {port}")
                break
            except Exception as e:
                print(f"❌ 端口 {port} 启动失败: {str(e)}")
                if port == ports_to_try[-1]:  # 最后一个端口也失败了
                    print("🔧 尝试使用随机端口...")
                    try:
                        demo.launch(
                            server_name="0.0.0.0",
                            server_port=0,  # 使用随机端口
                            share=False,
                            debug=False,
                            show_error=True,
                            inbrowser=True,
                            prevent_thread_lock=False
                        )
                        print("✅ 使用随机端口启动成功")
                        break
                    except Exception as final_e:
                        print(f"❌ 所有尝试都失败了: {str(final_e)}")
                        raise
                continue
        
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        print("💡 请检查:")
        print("1. 是否安装了 gradio：pip install gradio")
        print("2. 是否正确设置了 QWEN_API_KEY 环境变量") 
        print("3. 是否有网络连接")

if __name__ == "__main__":
    main()