import networkx as nx
import matplotlib.pyplot as plt
import random

# 创建一个有向图（因为对话是有方向性的）
# G = nx.DiGraph()

# # 添加节点（代表三个角色）
# G.add_node("User")
# G.add_node("Assistant")
# G.add_node("BudgetAdvisor")

# # 添加边（表示谁可以发消息给谁）
# G.add_edge("User", "Assistant")         # User 可以发消息给 Assistant
# G.add_edge("User", "BudgetAdvisor")     # User 可以发消息给 BudgetAdvisor
# G.add_edge("Assistant", "User")         # Assistant 可以回 User
# G.add_edge("Assistant", "BudgetAdvisor") # Assistant 可以发消息给 BudgetAdvisor
# G.add_edge("BudgetAdvisor", "Assistant") # BudgetAdvisor 可以回 Assistant

# # 画图显示
# plt.figure(figsize=(8, 5))
# pos = nx.spring_layout(G)  # 自动布局
# nx.draw(G, pos, with_labels=True, node_size=2000, node_color="lightblue", font_size=12, font_weight="bold", arrows=True)
# plt.title("Chat Path Graph")
# plt.show()


# 创建有向图
G = nx.DiGraph()

# 添加节点
roles = ["User", "Assistant", "BudgetAdvisor", "HotelAdvisor"]
for role in roles:
    G.add_node(role)

# 添加边
edges = [
    ("User", "Assistant"), ("User", "BudgetAdvisor"), ("User", "HotelAdvisor"),
    ("Assistant", "User"), ("Assistant", "BudgetAdvisor"), ("Assistant", "HotelAdvisor"),
    ("BudgetAdvisor", "Assistant"), 
    ("HotelAdvisor", "Assistant")
]
G.add_edges_from(edges)

# 绘制更新后的图
plt.figure(figsize=(10, 7))
pos = nx.spring_layout(G)
nx.draw(G, pos, with_labels=True, node_size=3000, node_color="lightblue", font_size=12, font_weight="bold", arrows=True)
plt.title("Updated Chat Path Graph")
plt.show()