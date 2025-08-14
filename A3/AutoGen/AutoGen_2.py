''' AutoGen 2.0 示例：旅行规划助手'''
# travel_planner.py
import autogen
from autogen import Agent, AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
import random
import json
import networkx as nx
import matplotlib.pyplot as plt

# 设置 LLM 配置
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


# 创建 UserProxyAgent（代表用户）
user_proxy = autogen.UserProxyAgent(
    name="User",
    system_message="""你是用户代理，负责：
    1. 接收用户的旅行需求并启动对话
    2. 协调多个助手之间的交流流程
    3. 收集并整合最终建议反馈给用户
    4. 控制对话结束或继续
    
    你的职责包括：
    - 确保所有问题都被正确传递给对应专家
    - 验证回复是否满足用户需求
    - 在必要时提出追问以获取更多信息
    """,
    code_execution_config={
        "last_n_messages": 2,
        "work_dir": "groupchat",
        "use_docker": False  # 不使用 Docker
    }
)

# 创建 TravelExpert（旅行专家）
travel_expert = autogen.AssistantAgent(
    name="TravelExpert",
    system_message="""你是旅行规划专家，擅长根据用户需求推荐合适的旅行目的地。你的职责包括：
    1. 根据用户的偏好（如季节、预算、兴趣）推荐最佳旅行地点
    2. 提供景点介绍、交通方式和最佳旅行时间建议
    3. 与其他专家协作，确保推荐方案可行
    4. 回答与旅行相关的常识性问题

    请遵循以下原则：
    - 提供至少两个备选方案供用户选择
    - 强调每个地点的独特之处和适合人群
    - 结合当前季节和节假日给出实用建议
    """,
    llm_config=llm_config
)

# 创建 BudgetAdvisor（预算顾问）
budget_advisor = autogen.AssistantAgent(
    name="BudgetAdvisor",
    system_message="""你是预算顾问，专注于帮助用户制定合理的旅行开支计划。你的职责包括：
    1. 根据用户总预算，拆解交通、住宿、餐饮、门票等各项支出
    2. 提供节省成本的建议（如淡季出行、经济型住宿）
    3. 对比不同方案的花费差异
    4. 给出预算调整建议

    请遵循以下原则：
    - 使用真实市场价格进行估算
    - 区分“舒适型”和“经济型”两种预算方案
    - 提醒可能的隐藏费用（如行李托运、景区电瓶车）
    """,
    llm_config=llm_config
)
# 创建 ActivityPlanner（活动策划师）
activity_planner = autogen.AssistantAgent(
    name="ActivityPlanner",
    system_message="""你是活动策划师，擅长为用户提供详细的旅行日程和活动安排。你的职责包括：
    1. 制定每日行程，合理安排时间和路线
    2. 推荐当地特色体验（如美食、文化表演、手工艺课程）
    3. 避免行程过密，保持合理节奏
    4. 考虑天气、交通等因素优化安排

    请遵循以下原则：
    - 每天安排不超过3-4个主要活动
    - 给出出发时间、预计用时和交通方式建议
    - 加入自由活动时间让用户自主探索
    """,
    llm_config=llm_config
)

# 创建 HotelAdvisor（酒店顾问）
hotel_advisor = autogen.AssistantAgent(
    name="HotelAdvisor",
    system_message="""你是酒店顾问，专注于根据用户的预算和偏好推荐合适的住宿方案。你的职责包括：
    1. 根据预算推荐不同档次的住宿选择（经济型、舒适型、豪华型）
    2. 提供地理位置建议（如靠近景点、交通枢纽）
    3. 对比不同平台价格（如携程、Airbnb）
    4. 提醒取消政策、入住须知等注意事项

    请遵循以下原则：
    - 至少提供两个备选酒店，并说明优缺点
    - 建议提前预订的时间节点
    - 如果有亲子、情侣、商务等特殊需求，请特别说明
    """,
    llm_config=llm_config
)

def create_chat_graph():
    G = nx.DiGraph()

    # 添加节点
    for agent in groupchat.agents:
        G.add_node(agent.name, label=agent.name)

    # 定义角色之间的“默认”通信规则（谁可以发消息给谁）
    communication_rules = {
        "User": ["TravelExpert"],  # 用户只能和 TravelExpert 对话
        "TravelExpert": ["BudgetAdvisor", "ActivityPlanner", "HotelAdvisor"],  # 专家能和多个角色沟通
        "BudgetAdvisor": ["TravelExpert"],  # 预算顾问只能回 TravelExpert
        "ActivityPlanner": ["TravelExpert"],  # 活动策划师也只能回 TravelExpert
        "HotelAdvisor": ["TravelExpert"]  # 酒店顾问也只能回 TravelExpert
    }
    """edges = [
        ("User", "TravelExpert"),  # 用户只能和 TravelExpert 对话
        ("TravelExpert", "BudgetAdvisor"), # 专家能和多个角色沟通
        ("TravelExpert", "ActivityPlanner"),
        ("TravelExpert", "HotelAdvisor"),
        ("BudgetAdvisor", "TravelExpert"), # 预算顾问只能回 TravelExpert
        ("ActivityPlanner", "TravelExpert") # 活动策划师也只能回 TravelExpert
        ("HotelAdvisor", "TravelExpert"), # 酒店顾问也只能回 TravelExpert
    ]"""
    # 自动添加边
    for from_node, to_nodes in communication_rules.items():
        for to_node in to_nodes:
            G.add_edge(from_node, to_node)

    return G

# 可视化聊天路径图
def visualize_chat_graph(G):
    plt.figure(figsize=(10, 6))
    pos = nx.spring_layout(G)
    
    # 绘制节点
    nx.draw_networkx_nodes(G, pos, node_size=2000, alpha=0.8)
    
    # 绘制带箭头的边
    nx.draw_networkx_edges(G, pos, edgelist=G.edges(), arrowstyle='->', arrowsize=20)
    
    # 绘制节点标签
    nx.draw_networkx_labels(G, pos, font_size=12, font_weight="bold")
    
    plt.title("Travel Planning Chat Graph")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig("chat_graph.png")
    plt.show()

# 创建群聊管理器并使用图结构控制发言顺序
class GraphBasedGroupChatManager(GroupChatManager):
    def __init__(self, groupchat, graph, llm_config=None, **kwargs):
        super().__init__(groupchat=groupchat, llm_config=llm_config, **kwargs)
        self.graph = graph  # NetworkX 图结构

    def select_next_speaker(self, last_speaker, selector=None):
        """根据图结构选择下一个合法发言人"""
        possible_agents = list(self.graph.successors(last_speaker))
        if not possible_agents:
            return None  # 结束对话
        return random.choice(possible_agents)  # 或者用 AI 模型选择

#创建群聊
groupchat = autogen.GroupChat(
    agents=[user_proxy, travel_expert, budget_advisor, activity_planner, hotel_advisor],
    messages=[],
    max_round=10,  # 最大对话轮数
)

chat_graph = create_chat_graph()
manager = GraphBasedGroupChatManager(
    groupchat=groupchat,
    graph=chat_graph,
    llm_config=llm_config
)

visualize_chat_graph(chat_graph)

def run_travel_planning_scenario():
    """运行旅行规划场景"""
    print("AutoGen 旅行规划助手实战测试")
    print("=" * 50)
    print()
    print("场景及角色说明：")
    print("- 用户：提出旅行需求")
    print("- 旅行专家：推荐目的地和活动")
    print("- 预算顾问：制定预算计划")
    print("- 活动策划师：安排详细行程")
    print("- 酒店顾问：推荐住宿方案")
    print()
    
    # 启动对话
    try:
        user_proxy.initiate_chat(
            manager,
            message="我想去一个适合夏天的家庭度假地，预算大约每人8000元，有什么推荐吗？"
        )
        manager.run()  # 启动群聊管理器
    except Exception as e:
        print(f"对话过程中发生错误: {e}")

if __name__ == "__main__":
    run_travel_planning_scenario()
    print("旅行规划助手对话已结束，感谢使用！")