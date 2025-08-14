import streamlit as st
import os
import pandas as pd
import plotly.express as px # plotly.express 模块用于绘制交互式图表
from csv_assistant_general import CSVAssistant as GeneralAssistant
from csv_assistant_focused import CSVAssistant as FocusedAssistant

# 网页设置
st.set_page_config(page_title="CSV智能分析助手", page_icon="📊", layout="wide")
st.title("📊 CSV智能分析助手")
st.write("集成通用分析与专注分析两种模式")

# 侧边栏选择模式
mode = st.sidebar.radio("请选择分析模式", ("通用分析", "专注分析")) # 可选项为：“通用分析” 和 “专注分析”

# 文件上传或使用默认
default_csv = "ecommerce_sales.csv"
uploaded_file = st.sidebar.file_uploader("上传CSV文件", type=['csv'])
if uploaded_file:
    csv_file_path = "uploaded_data.csv"
    with open(csv_file_path, "wb") as f: # "wb" 以二进制写入的方式打开文件
        f.write(uploaded_file.getbuffer()) # .getbuffer()获取一个指向文件内容的只读缓冲区，这允许你直接将这些字节写入另一个文件或进行其他处理，而无需额外的内存开销。
    st.sidebar.success("文件上传成功！") # 在侧边栏显示一条成功消息
else:
    csv_file_path = default_csv
    if not os.path.exists(csv_file_path):
        st.warning("未检测到默认数据，请上传CSV文件")
        st.stop() # 终止当前页面脚本的后续代码执行 不会关闭整个应用

# 初始化助手
if mode == "通用分析":
    # session_state -> 保持状态，避免每次刷新都重新加载模型/数据
    # not in: 第一次运行这个模式 && !=: 换了一个不同的 CSV 文件 -> 重新创建一个新的助手对象
    if "general_assistant" not in st.session_state or st.session_state.get("csv_path") != csv_file_path:
        st.session_state.general_assistant = GeneralAssistant(csv_file_path)
        st.session_state.csv_path = csv_file_path
    # assistant 变量是一个 引用（reference），指向 st.session_state.general_assistant 所保存的对象。
    assistant = st.session_state.general_assistant
else:
    if "focused_assistant" not in st.session_state or st.session_state.get("csv_path") != csv_file_path:
        st.session_state.focused_assistant = FocusedAssistant(csv_file_path)
        st.session_state.csv_path = csv_file_path
    assistant = st.session_state.focused_assistant

# 数据预览
df = pd.read_csv(csv_file_path)
st.subheader("数据预览") # 添加一个子标题“数据预览”
st.dataframe(df.head()) # st.dataframe() 显示表格形式的数据（只显示前5行）

# 基本统计信息
st.subheader("基本统计")
col1, col2, col3, col4 = st.columns(4) # st.columns(n) 创建 n 列布局
with col1:
    # st.metric() 显示为仪表盘风格指标
    st.metric("总记录数", len(df))
with col2:
    st.metric("总销售额", f"¥{df['total_amount'].sum():,.2f}" if 'total_amount' in df.columns else "-")
with col3:
    st.metric("平均订单", f"¥{df['total_amount'].mean():.2f}" if 'total_amount' in df.columns else "-")
with col4:
    st.metric("产品类别", int(df['category'].nunique()) if 'category' in df.columns else "-")

# 智能对话/分析
st.subheader("智能对话/分析")
user_query = st.text_input("请输入您的问题：", key="user_input") # st.text_input() 创建文本输入框，让用户输入问题
if st.button("提交查询") or user_query:
    with st.spinner("正在分析..."): # st.spinner() 显示加载动画，提示用户正在处理
        if mode == "通用分析":

            # getattr(object, attribute_name[, default])
            # object: 想要从中获取属性或方法的对象
            # attribute_name: 一个字符串，表示你想要获取的属性或方法的名字
            # default (可选): 如果指定的属性或方法不存在，getattr 将返回该默认值。如果不提供此参数，并且找不到属性或方法，则会抛出 AttributeError
            chat_func = getattr(assistant, "chat_with_tools", None)
            
            # if callable(chat_func):检查 chat_func 是否是一个可调用对象（即是否是一个方法）
            if callable(chat_func):
                result = chat_func(user_query)
                # 分块展示本地分析和联网搜索
                # isinstance(result, str) 的意思是：判断变量 result 是否是一个字符串（str 类型）
                if isinstance(result, str) and "【本地分析】" in result and "【联网搜索】" in result:
                    
                    # .split()：将字符串按照指定的分隔符分割成多个部分，并返回一个列表。
                    # str.split(separator, maxsplit)
                    # separator：分隔符，提示在哪里切分字符串。可以是一个字符、单词或任意字符串。
                    # maxsplit：最多分割几次。默认是 -1，表示不限制次数，全部分割。
                    local, web = result.split("【联网搜索】", 1)
                    st.markdown("**本地分析：**")
                    st.write(local.replace("【本地分析】", "").strip()) # replace(): 清理字符串内容
                    st.markdown("**联网搜索：**")
                    st.write(web.strip())
                else:
                    st.write(result)
            else:
                st.write("**未找到分析方法**")
        else:
            query_func = getattr(assistant, "query_csv", None)
            analyze_func = getattr(assistant, "analyze_csv", None)
            summary_func = getattr(assistant, "get_csv_summary", None)
            if callable(query_func):
                st.markdown("**CSV Agent查询结果：**")
                response = query_func(user_query)
                st.write(response)
            if callable(analyze_func):
                st.markdown("**深度分析结果：**")
                tool_response = analyze_func(user_query)
                st.write(tool_response)
            if callable(summary_func):
                st.markdown("**数据摘要：**")
                st.text(summary_func())

# 数据可视化
st.subheader("数据可视化")

# 销售趋势折线图
if 'order_date' in df.columns and 'total_amount' in df.columns:
    df['order_date'] = pd.to_datetime(df['order_date'])
    monthly_sales = df.groupby(df['order_date'].dt.to_period('M'))['total_amount'].sum() # .to_period('M') 表示按月聚合
    # plotly.express.line() 创建折线图
    fig_trend = px.line(
        x=monthly_sales.index.astype(str), # .atype(str): 将数据类型转换为字符串（str）
        y=monthly_sales.values,
        title="月度销售趋势",
        labels={'x': '月份', 'y': '销售额'}
    )
    st.plotly_chart(fig_trend, use_container_width=True) # use_container_width=True：让图表宽度自动适应页面容器

# 分类销售饼图
if 'category' in df.columns and 'total_amount' in df.columns:
    category_sales = df.groupby('category')['total_amount'].sum()
    # px.pie() 创建饼图
    fig_pie = px.pie(
        values=category_sales.values,
        names=category_sales.index,
        title="各类别销售占比"
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# 地区销售柱状图
if 'region' in df.columns and 'total_amount' in df.columns:
    regional_sales = df.groupby('region')['total_amount'].sum()
    regional_sales = pd.Series(regional_sales).sort_values(ascending=False)
    # px.bar()创建柱状图
    fig_bar = px.bar(
        x=regional_sales.index,
        y=regional_sales.values,
        title="各地区销售额",
        labels={'x': '地区', 'y': '销售额'}
    )
    st.plotly_chart(fig_bar, use_container_width=True)