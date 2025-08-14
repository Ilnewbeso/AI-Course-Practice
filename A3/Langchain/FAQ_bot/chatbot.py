# chatbot.py

from rag_engine import retrieve_relevant_docs
from deepseek_wrapper import DeepSeekLLM
import config
import time
import sys

def show_welcome():
    print("您好，我是您的智能客服助手，很高兴为您服务！")
    print("您可以随时输入 '退出' 或 'q' 来结束对话。\n")

def get_user_input():
    return input("客户：")

def print_stream(content: str, delay: float = 0.02):
    """逐字符打印，模拟打字效果"""
    for char in content:
        print(char, end='', flush=True)
        time.sleep(delay)

def rag_qa(query: str, history=None, stream_output=False) -> str:
    # Step 1: 检索相关文档
    docs = retrieve_relevant_docs(query)

    if not docs:
        response = "抱歉，我暂时无法找到与您问题相关的信息。"
        if stream_output:
            print("客服助手：", end='', flush=True)
            print_stream(response)
            print()  # 换行
        else:
            print(f"客服助手：{response}")
        return response

    context = "\n\n".join([doc.page_content for doc in docs])

    history_str = ""
    if history:
        history_str = "\n".join([f"客户：{q}\n客服助手：{a}" for q, a in history])
        history_str += f"\n客户：{query}\n客服助手："
    else:
        history_str = f"客户：{query}\n客服助手："

    prompt = f"""你是一个专业的客服助手，请根据以下信息回答客户问题。

【角色设定】
- 名字：小智
- 身份：某电商平台智能客服
- 风格：亲切、专业、简洁明了

【知识库内容】：
{context}

【对话历史】：
{history_str}

请按照以下要求作答：
1. 回答必须基于知识库内容，不要编造。
2. 如果没有相关信息，请说明原因。
3. 保持口语化表达，避免使用"根据资料显示"等生硬语句。
4. 不要使用 markdown 格式，直接输出自然语言回答。

客服助手："""

    # Step 2: 调用 DeepSeek
    if stream_output:
        print("客服助手：", end='', flush=True)
        full_response = ""
        try:
            for content in DeepSeekLLM.ask_deepseek_stream(prompt=prompt):
                if content:  # 确保内容不为空
                    full_response += content
                    print_stream(content)
            print()  # 最后换行
            return full_response
        except Exception as e:
            error_msg = f"抱歉，我现在遇到了一些技术问题，请稍后再试。错误：{str(e)}"
            print_stream(error_msg)
            print()
            return error_msg
    else:
        try:
            response = DeepSeekLLM.ask_deepseek(prompt=prompt)
            print(f"客服助手：{response}")
            return response
        except Exception as e:
            error_msg = f"抱歉，我现在遇到了一些技术问题，请稍后再试。错误：{str(e)}"
            print(f"客服助手：{error_msg}")
            return error_msg

def main():
    show_welcome()
    conversation_history = []

    while True:
        try:
            user_input = get_user_input().strip()

            if user_input.lower() in ['退出', 'exit', 'q']:
                print("客服助手：感谢您的咨询，祝您生活愉快，再见！")
                break

            if not user_input:  # 处理空输入
                print("客服助手：请输入您的问题。")
                continue

            # 启用流式输出
            response = rag_qa(user_input, conversation_history, stream_output=True)
            conversation_history.append((user_input, response))

            # 保持对话历史在合理长度
            if len(conversation_history) > 5:
                conversation_history.pop(0)
                
        except KeyboardInterrupt:
            print("\n客服助手：感谢您的咨询，祝您生活愉快，再见！")
            break
        except Exception as e:
            print(f"\n程序出现异常：{e}")
            print("客服助手：抱歉，系统出现异常，请稍后再试。")

if __name__ == "__main__":
    main()