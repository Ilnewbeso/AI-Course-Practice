"""
AutoGen 代码编写场景实现
场景：用户 -> 程序员 -> 代码审查员 的协作流程
"""

import autogen
from typing import Dict, List

# 导入配置管理器
from config_manager import ConfigManager

# 第一步：安全地加载配置
def load_llm_config():
    """安全地加载LLM配置"""
    config_manager = ConfigManager()
    
    try:
        # 优先使用环境变量
        return config_manager.get_llm_config(method="env")
    except Exception as e:
        print(f"环境变量加载失败: {e}")
        print("尝试从配置文件加载...")
        
        try:
            return config_manager.get_llm_config(method="file")
        except Exception as e:
            print(f"配置文件加载也失败: {e}")
            print("请检查你的API配置")
            raise

# 第二步：创建LLM配置
llm_config = load_llm_config()

# Agent
# ├── llm_config        ← 控制 LLM 行为（模型、温度、最大 token 数等）
# ├── system_message    ← 定义 agent 的角色和能力
# ├── code_execution_config  ← 控制是否能执行代码及其策略
# ├── human_input_mode  ← 决定何时需要用户输入
# └── max_consecutive_auto_reply ← 控制自动回复的次数

# 用户 → 启动聊天 → 程序员写代码 → 用户代理执行代码 → 代码审查员检查 → 反馈结果 → 用户确认

# 第三步：创建用户代理 (UserProxy)
user_proxy = autogen.UserProxyAgent(
    name="用户",
    human_input_mode="ALWAYS",  # 始终等待人类输入  "NEVER"==不需要人工输入，自动运行
    max_consecutive_auto_reply=0,  # 不自动回复
    code_execution_config={
        "work_dir": "coding_workspace",  # 代码执行目录
        "use_docker": False,  # 是否使用Docker（建议生产环境使用）
    },
    system_message="""你是用户代理，负责：
1. 接收用户的编程需求
2. 执行程序员提供的代码
3. 提供执行结果反馈
4. 协调整个对话流程
"""
)

# 第四步：创建程序员助手
programmer = autogen.AssistantAgent(
    name="程序员",
    llm_config=llm_config,
    system_message="""你是一位经验丰富的Python程序员，负责：
1. 理解用户的编程需求
2. 编写清晰、高效的Python代码
3. 提供代码说明和使用方法
4. 根据代码审查员的建议改进代码

编写代码时请遵循以下原则：
- 代码要简洁易懂
- 添加必要的注释
- 处理可能的异常情况
- 提供使用示例
"""
)

# 第五步：创建代码审查员
code_reviewer = autogen.AssistantAgent(
    name="代码审查员",
    llm_config=llm_config,
    system_message="""你是一位专业的代码审查员，负责：
1. 审查程序员编写的代码
2. 检查代码的正确性、效率和安全性
3. 提出改进建议
4. 确保代码符合最佳实践

审查重点：
- 代码逻辑是否正确
- 是否有潜在的bug或安全问题
- 代码风格是否规范
- 性能是否可以优化
- 错误处理是否完善
"""
)

# 第六步：创建群聊管理器
def create_group_chat():
    """创建群聊管理器"""
    group_chat = autogen.GroupChat(
        agents=[user_proxy, programmer, code_reviewer],
        messages=[],
        max_round=10,  # 最大对话轮数
        speaker_selection_method="round_robin",  # 轮流发言
    )
    
    manager = autogen.GroupChatManager(
        groupchat=group_chat,
        llm_config=llm_config,
        system_message="""你是群聊管理员，负责协调对话流程：
1. 确保每个参与者都能充分表达观点
2. 维持对话的逻辑顺序
3. 在适当时候总结讨论结果
4. 确保任务能够顺利完成
"""
    )
    
    return manager

manager = create_group_chat()

# 第七步：主要执行函数
def run_coding_scenario():
    """运行代码编写场景"""
    print("AutoGen 代码编写场景实战测试")
    print("=" * 50)
    print()
    print("场景及角色说明：")
    print("- 用户：提出编程需求")
    print("- 程序员：编写代码")
    print("- 代码审查员：审查和改进代码")
    print()
    print("请输入你的编程需求，例如：")
    print("'请帮我写一个计算斐波那契数列的函数'")
    print()
    
    # 创建群聊管理器
    manager = create_group_chat()
    
    # 启动对话
    try:
        user_proxy.initiate_chat(
            manager,
            message="代码辅助程序已开启，用户可以提出编程需求。"
        )
    except KeyboardInterrupt:
        print("\n对话已结束，感谢使用！")
    except Exception as e:
        print(f"发生错误: {e}")

# 第八步：简化版本（用于测试）
def run_simple_scenario():
    """运行简化版本的对话（用于测试配置）"""
    print("测试简化版本的代码编写场景")
    
    # 直接两个agent对话
    user_proxy.initiate_chat(
        programmer,
        message="请写一个简单的Hello World程序，并解释代码的作用。"
    )

if __name__ == "__main__":
    print("选择运行模式：")
    print("1. 完整的群聊场景（推荐）")
    print("2. 简化测试版本")
    
    choice = input("请输入选择 (1 或 2): ").strip()
    
    if choice == "2":
        run_simple_scenario()
    else:
        run_coding_scenario()


# 以上代码实现了一个完整的代码编写协作场景，包含用户、程序员和代码审查员的角色。
# 用户可以提出编程需求，程序员编写代码，代码审查员进行审查和改进。
# 通过群聊管理器协调对话流程，确保任务顺利完成。


# 代码详细解释
# 让我逐段为你解释这个代码：
# 1. 配置部分（第一二步）

# 我们使用了你之前准备的DeepSeek配置
# temperature=0.7 控制生成文本的随机性
# timeout=600 设置API调用超时时间

# 2. UserProxy创建（第三步）

# human_input_mode="ALWAYS" 意味着会等待你的输入
# code_execution_config 配置了代码执行环境
# system_message 定义了这个agent的角色

# 3. Assistant创建（第四五步）

# 程序员和代码审查员都有明确的职责定义
# 每个都有专门的系统提示词

# 4. 群聊管理（第六步）

# GroupChat 管理多个agent的对话
# speaker_selection_method 控制发言顺序

# 第六步：使用步骤

# 首先，将你的DeepSeek API密钥填入代码中
# 然后，运行程序选择模式
# 接着，输入你的编程需求
# 最后，观察三个agent的协作过程