import gradio as gr
import requests
import json
import os
import time
import logging
from typing import List, Tuple, Dict, Any
from datetime import datetime
import threading
import queue

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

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
        
        # 配置参数
        self.config = {
            "model": "qwen-turbo",
            "temperature": 0.7,
            "top_p": 0.8,
            "max_tokens": 2000,
            "timeout": 30,
            "max_retries": 3,
            "retry_delay": 1
        }
        
        # 统计信息
        self.stats = {
            "total_messages": 0,
            "successful_responses": 0,
            "failed_responses": 0,
            "start_time": time.time()
        }
        
    def update_config(self, **kwargs):
        """更新配置参数"""
        for key, value in kwargs.items():
            if key in self.config:
                self.config[key] = value
                logger.info(f"配置更新: {key} = {value}")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        uptime = time.time() - self.stats["start_time"]
        return {
            **self.stats,
            "uptime_seconds": uptime,
            "success_rate": self.stats["successful_responses"] / max(1, self.stats["total_messages"]) * 100
        }
    
    def _make_api_request(self, messages: List[Dict]) -> Tuple[bool, str]:
        """发送API请求，包含重试机制"""
        payload = {
            "model": self.config["model"],
            "input": {"messages": messages},
            "parameters": {
                "temperature": self.config["temperature"],
                "top_p": self.config["top_p"],
                "max_tokens": self.config["max_tokens"]
            }
        }
        
        for attempt in range(self.config["max_retries"]):
            try:
                logger.info(f"API请求尝试 {attempt + 1}/{self.config['max_retries']}")
                
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=self.config["timeout"]
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if 'output' in result and 'text' in result['output']:
                        return True, result['output']['text']
                    else:
                        error_msg = f"API响应格式错误: {result}"
                        logger.error(error_msg)
                        return False, error_msg
                elif response.status_code == 429:  # 率限制
                    wait_time = self.config["retry_delay"] * (2 ** attempt)
                    logger.warning(f"遇到速率限制，等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                    continue
                else:
                    error_msg = f"API调用失败 (状态码: {response.status_code}): {response.text}"
                    logger.error(error_msg)
                    if attempt == self.config["max_retries"] - 1:
                        return False, error_msg
                    
            except requests.exceptions.Timeout:
                error_msg = "请求超时"
                logger.warning(f"{error_msg}，尝试 {attempt + 1}/{self.config['max_retries']}")
                if attempt == self.config["max_retries"] - 1:
                    return False, f"{error_msg}，请检查网络连接或稍后重试"
                    
            except requests.exceptions.RequestException as e:
                error_msg = f"网络请求错误: {str(e)}"
                logger.error(error_msg)
                if attempt == self.config["max_retries"] - 1:
                    return False, error_msg
                    
            except Exception as e:
                error_msg = f"未知错误: {str(e)}"
                logger.error(error_msg)
                return False, error_msg
            
            # 等待后重试
            if attempt < self.config["max_retries"] - 1:
                time.sleep(self.config["retry_delay"])
        
        return False, "所有重试尝试都失败了"
    
    def chat(self, message: str, history: List[List[str]]) -> Tuple[str, List[List[str]]]:
        """处理聊天消息"""
        self.stats["total_messages"] += 1
        
        try:
            # 输入验证
            if not message or not message.strip():
                return "", history
            
            message = message.strip()
            
            # 构建消息历史
            messages = []
            for h in history:
                if len(h) >= 2 and h[0] and h[1]:
                    messages.append({"role": "user", "content": h[0]})
                    messages.append({"role": "assistant", "content": h[1]})
            
            # 添加当前消息
            messages.append({"role": "user", "content": message})
            
            # 限制历史消息长度，避免context过长
            max_history_pairs = 10
            if len(messages) > max_history_pairs * 2:
                messages = messages[-(max_history_pairs * 2):]
            
            # 发送请求
            success, response = self._make_api_request(messages)
            
            if success:
                self.stats["successful_responses"] += 1
                history.append([message, response])
                logger.info("消息处理成功")
            else:
                self.stats["failed_responses"] += 1
                error_response = f"❌ {response}\n\n💡 建议:\n- 检查网络连接\n- 稍后重试\n- 如问题持续，请联系管理员"
                history.append([message, error_response])
                logger.error(f"消息处理失败: {response}")
            
            return "", history
                
        except Exception as e:
            self.stats["failed_responses"] += 1
            error_msg = f"❌ 处理消息时出现未知错误: {str(e)}"
            history.append([message, error_msg])
            logger.error(f"聊天处理异常: {str(e)}")
            return "", history

def create_interface():
    """创建Gradio界面"""
    try:
        print("🚀 正在启动Gradio聊天界面...")
        
        # 初始化聊天机器人
        chatbot = QwenChatBot()
        
        # 自定义CSS样式
        custom_css = """
        .gradio-container {
            max-width: 1500px !important;
            margin: 0 auto !important;
        }
        .chatbot {
            height: 600px !important;
        }
        .message {
            padding: 10px !important;
            margin: 5px 0 !important;
            border-radius: 10px !important;
        }
        .user-message {
            background-color: #e3f2fd !important;
        }
        .bot-message {
            background-color: #f5f5f5 !important;
        }
        .settings-panel {
            background-color: #fafafa;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
        }
        """
        
        # 创建界面
        with gr.Blocks(
            title="Qwen AI 聊天助手",
            theme=gr.themes.Soft(),
            css=custom_css
        ) as demo:
            
            # 状态变量
            conversation_state = gr.State([])
            
            # 标题区域
            with gr.Row():
                with gr.Column():
                    gr.Markdown(
                        """
                        # 🤖 Qwen AI 聊天助手
                        
                        **基于通义千问大模型的智能对话系统**
                        
                        ✨ **功能**: 增强错误处理、重试机制、配置选项、统计信息
                        """
                    )
            
            # 主界面区域
            with gr.Row():
                # 左侧聊天区域
                with gr.Column(scale=3):
                    # 聊天显示区域
                    chatbot_display = gr.Chatbot(
                        label="💬 对话历史",
                        height=600,
                        type='messages',
                        show_copy_button=True,
                        show_share_button=False,
                        avatar_images=("🧑‍💻", "🤖"),
                        bubble_full_width=False
                    )
                    
                    # 输入区域
                    with gr.Row():
                        msg_input = gr.Textbox(
                            placeholder="💭 请输入您的问题... (支持多行输入，Shift+Enter换行)",
                            label="消息输入",
                            lines=3,
                            scale=4,
                            max_lines=10
                        )
                        with gr.Column(scale=1, min_width=100):
                            send_btn = gr.Button("📤 发送", variant="primary", size="lg")
                            voice_btn = gr.Button("🎤 语音", variant="secondary", size="sm")
                    
                    # 快捷操作区域
                    with gr.Row():
                        clear_btn = gr.Button("🗑️ 清空对话", variant="secondary")
                        retry_btn = gr.Button("🔄 重新生成", variant="secondary")
                        save_btn = gr.Button("💾 保存对话", variant="secondary")
                        load_btn = gr.Button("📁 加载对话", variant="secondary")
                
                # 右侧控制面板
                with gr.Column(scale=1, min_width=300):
                    # 模型配置
                    with gr.Accordion("⚙️ 模型配置", open=False):
                        model_select = gr.Dropdown(
                            choices=["qwen-turbo", "qwen-plus", "qwen-max"],
                            value="qwen-turbo",
                            label="模型选择",
                            info="选择不同的模型版本"
                        )
                        
                        temperature_slider = gr.Slider(
                            minimum=0.1,
                            maximum=2.0,
                            value=0.7,
                            step=0.1,
                            label="创造性 (Temperature)",
                            info="值越高回答越有创意"
                        )
                        
                        top_p_slider = gr.Slider(
                            minimum=0.1,
                            maximum=1.0,
                            value=0.8,
                            step=0.1,
                            label="多样性 (Top-p)",
                            info="控制回答的多样性"
                        )
                        
                        max_tokens_slider = gr.Slider(
                            minimum=100,
                            maximum=4000,
                            value=2000,
                            step=100,
                            label="最大长度",
                            info="限制回答的最大字数"
                        )
                        
                        apply_config_btn = gr.Button("✅ 应用配置", variant="primary")
                    
                    # 快速提示词
                    with gr.Accordion("💡 快速提示", open=True):
                        quick_prompts = [
                            "请帮我写一段代码",
                            "解释一个概念",
                            "翻译这段文字",
                            "总结一下内容",
                            "创作一个故事",
                            "分析这个问题"
                        ]
                        
                        for prompt in quick_prompts:
                            gr.Button(
                                prompt,
                                variant="secondary",
                                size="sm"
                            ).click(
                                lambda p=prompt: p,
                                outputs=msg_input
                            )
                    
                    # 统计信息
                    with gr.Accordion("📊 使用统计", open=False):
                        stats_display = gr.JSON(
                            label="系统统计",
                            value=chatbot.get_stats()
                        )
                        refresh_stats_btn = gr.Button("🔄 刷新统计", variant="secondary")
            
            # 使用说明
            with gr.Accordion("📖 使用说明与功能介绍", open=False):
                gr.Markdown("""
                ### 🌟 主要功能
                
                #### 💬 智能对话
                - **多轮对话**: 自动记忆上下文，支持连续对话
                - **智能理解**: 基于通义千问大模型，理解能力强
                - **快速响应**: 优化的网络请求，响应速度快
                
                #### 🛠️ 高级功能
                - **配置调节**: 可调节模型参数，自定义AI行为
                - **重试机制**: 自动重试失败的请求，提高成功率
                - **错误处理**: 友好的错误提示和处理建议
                - **统计监控**: 实时查看使用统计和系统状态
                
                #### 📱 界面特色
                - **响应式设计**: 适配不同屏幕尺寸
                - **快捷操作**: 一键清空、重试、保存对话
                - **快速提示**: 内置常用提示词，快速开始对话
                - **美化界面**: 现代化UI设计，使用体验佳
                
                ### 🚀 使用技巧
                
                1. **提问技巧**: 问题越具体，回答越准确
                2. **上下文**: 可以引用之前的对话内容
                3. **多任务**: 支持编程、写作、翻译、分析等多种任务
                4. **参数调节**: 根据需要调整创造性和多样性参数
                
                ### ⚠️ 注意事项
                
                - 请确保网络连接稳定
                - API密钥需要正确配置
                - 遇到错误可尝试重新发送或调整参数
                - 长时间无响应可刷新页面重试
                """)
            
            # 辅助函数
            def chat_wrapper(message: str, history):
                """包装聊天函数以适配新的消息格式"""
                try:
                    if not message or not message.strip():
                        return "", history
                    
                    # 将新格式转换为旧格式
                    old_history = []
                    if history:
                        i = 0
                        while i < len(history):
                            if (i + 1 < len(history) and 
                                isinstance(history[i], dict) and 
                                isinstance(history[i+1], dict) and
                                history[i].get('role') == 'user' and 
                                history[i+1].get('role') == 'assistant'):
                                
                                user_msg = history[i].get('content', '')
                                assistant_msg = history[i+1].get('content', '')
                                old_history.append([user_msg, assistant_msg])
                                i += 2
                            else:
                                i += 1
                    
                    # 调用聊天函数
                    _, updated_history = chatbot.chat(message, old_history)
                    
                    # 转换回新格式
                    new_history = []
                    for user_msg, assistant_msg in updated_history:
                        new_history.append({"role": "user", "content": user_msg})
                        new_history.append({"role": "assistant", "content": assistant_msg})
                    
                    return "", new_history
                    
                except Exception as e:
                    logger.error(f"聊天包装函数错误: {str(e)}")
                    error_msg = f"❌ 处理消息时出错: {str(e)}"
                    new_history = history or []
                    new_history.extend([
                        {"role": "user", "content": message},
                        {"role": "assistant", "content": error_msg}
                    ])
                    return "", new_history
            
            def send_message(message, history):
                """发送消息"""
                if message and message.strip():
                    return chat_wrapper(message, history)
                return message, history
            
            def clear_chat():
                """清空对话"""
                return "", []
            
            def retry_last(history):
                """重新生成最后一个回答"""
                if history and len(history) >= 2:
                    last_user_msg = None
                    # 找到最后一个用户消息
                    for i in range(len(history) - 1, -1, -1):
                        if isinstance(history[i], dict) and history[i].get('role') == 'user':
                            last_user_msg = history[i].get('content', '')
                            # 移除最后一轮对话
                            history = history[:i]
                            break
                    
                    if last_user_msg:
                        return chat_wrapper(last_user_msg, history)
                
                return "", history
            
            def apply_config(model, temp, top_p, max_tokens):
                """应用配置更改"""
                try:
                    chatbot.update_config(
                        model=model,
                        temperature=temp,
                        top_p=top_p,
                        max_tokens=int(max_tokens)
                    )
                    gr.Info("✅ 配置已更新!")
                    return chatbot.get_stats()
                except Exception as e:
                    gr.Error(f"❌ 配置更新失败: {str(e)}")
                    return chatbot.get_stats()
            
            def refresh_stats():
                """刷新统计信息"""
                return chatbot.get_stats()
            
            def save_conversation(history):
                """保存对话"""
                try:
                    if not history:
                        gr.Warning("没有对话内容可保存")
                        return
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"conversation_{timestamp}.json"
                    
                    # 这里可以实现保存逻辑
                    gr.Info(f"💾 对话已保存 (功能演示): {filename}")
                except Exception as e:
                    gr.Error(f"❌ 保存失败: {str(e)}")
            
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
            
            apply_config_btn.click(
                apply_config,
                inputs=[model_select, temperature_slider, top_p_slider, max_tokens_slider],
                outputs=[stats_display]
            )
            
            refresh_stats_btn.click(
                refresh_stats,
                outputs=[stats_display]
            )
            
            save_btn.click(
                save_conversation,
                inputs=[chatbot_display]
            )
        
        return demo
        
    except Exception as e:
        logger.error(f"创建界面失败: {str(e)}")
        raise

def main():
    """主函数"""
    try:
        # 环境检查
        api_key = os.getenv('QWEN_API_KEY')
        if not api_key:
            print("❌ 错误: 未找到 QWEN_API_KEY 环境变量")
            print("💡 请设置环境变量:")
            print("   Windows: set QWEN_API_KEY=your_api_key")
            print("   Linux/Mac: export QWEN_API_KEY=your_api_key")
            return
        
        print(f"✅ API Key已配置: {api_key[:10]}...")
        
        # 创建并启动界面
        demo = create_interface()
        
        print("🎉 界面创建成功!")
        print("🌐 启动Web服务器...")
        
        # 启动配置
        launch_config = {
            "server_name": "0.0.0.0",
            "share": False,
            "debug": False,
            "show_error": True,
            "inbrowser": True,
            "prevent_thread_lock": False,
            "favicon_path": None,
            "ssl_verify": False
        }
        
        # 尝试多个端口
        ports_to_try = [7860, 7861, 7862, 7863, 7864, 8080, 8081, 8082]
        
        for port in ports_to_try:
            try:
                print(f"🔄 尝试端口 {port}...")
                demo.launch(server_port=port, **launch_config)
                print(f"✅ 成功启动在端口 {port}")
                print(f"🌐 访问地址: http://localhost:{port}")
                break
            except Exception as e:
                print(f"❌ 端口 {port} 启动失败: {str(e)}")
                if port == ports_to_try[-1]:  # 最后一个端口
                    print("🔧 尝试使用随机端口...")
                    try:
                        demo.launch(server_port=0, **launch_config)
                        print("✅ 使用随机端口启动成功")
                        break
                    except Exception as final_e:
                        logger.error(f"所有启动尝试都失败了: {str(final_e)}")
                        raise
                continue
        
    except KeyboardInterrupt:
        print("\n👋 用户中断，正在退出...")
    except Exception as e:
        logger.error(f"启动失败: {str(e)}")
        print("💡 请检查:")
        print("1. 是否安装了依赖: pip install gradio requests")
        print("2. 是否正确设置了 QWEN_API_KEY 环境变量") 
        print("3. 是否有网络连接")
        print("4. 是否有端口访问权限")

if __name__ == "__main__":
    main()