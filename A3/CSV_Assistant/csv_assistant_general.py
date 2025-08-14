import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from typing import List, Dict, Any, Optional
import os
import json
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pydantic import BaseModel, Field

# 更新的LangChain导入
from langchain_openai import OpenAI
from langchain.tools import BaseTool
from langchain.schema import BaseMessage
from langchain.agents import create_react_agent, AgentExecutor
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferWindowMemory

# 导入搜索工具（如果存在）
from search_tool import search_tool

# 导入配置（如果存在）
from config import Config

class ToolInputSchema(BaseModel):
    input: str = Field(..., description="用户查询")

class SalesAnalysisTool(BaseTool):
    name: str = "sales_analysis"
    description: str = "分析销售数据，提供销售趋势、热门产品、地区分布等信息"
    args_schema: type = ToolInputSchema # 输入参数的格式定义（Pydantic Model）
    csv_file_path: str = ""
    df: Optional[pd.DataFrame] = None # 加载后的 DataFrame 数据，初始为 None

    def set_csv_file_path(self, csv_file_path: str):
        self.csv_file_path = csv_file_path
        try:
            # object.__setattr__ 避免 Pydantic 对 df 字段的类型检查报错
            object.__setattr__(self, 'df', pd.read_csv(csv_file_path))
        except Exception as e:
            print(f"读取CSV文件失败: {e}")

    def _run(self, input: str) -> str:
        query = input
        try:
            if "趋势" in query or "trend" in query.lower():
                return self._sales_trend_analysis()
            elif "热门" in query or "popular" in query.lower():
                return self._popular_products_analysis()
            elif "地区" in query or "region" in query.lower():
                return self._regional_analysis()
            elif "客户" in query or "customer" in query.lower():
                return self._customer_analysis()
            else:
                return self._general_analysis()
        except Exception as e:
            return f"分析过程中出现错误: {str(e)}"
    
    def _sales_trend_analysis(self) -> str:
        """销售趋势分析"""
        if self.df is None:
            return "数据未加载"
        
        self.df['order_date'] = pd.to_datetime(self.df['order_date'])
        monthly_sales = self.df.groupby(self.df['order_date'].dt.to_period('M'))['total_amount'].sum()
        
        result = "销售趋势分析:\n"
        result += f"总销售额: ¥{self.df['total_amount'].sum():,.2f}\n"
        result += f"- 订单总数: {len(self.df)}\n"
        result += f"- 平均订单金额: ¥{self.df['total_amount'].mean():.2f}\n"
        result += f"- 最高月销售额: ¥{monthly_sales.max():,.2f}\n"
        result += f"- 最低月销售额: ¥{monthly_sales.min():,.2f}\n"
        
        return result
    
    def _popular_products_analysis(self) -> str:
        """热门产品分析"""
        if self.df is None:
            return "数据未加载"
        
        product_sales = self.df.groupby('product_name')['total_amount'].sum()
        product_sales = product_sales.sort_values(ascending=False)
        category_sales = self.df.groupby('category')['total_amount'].sum()
        category_sales = category_sales.sort_values(ascending=False)
        
        result = "热门产品分析:\n"
        result += "热门产品TOP5:\n"
        # .head(n=5) 是 Pandas 中的一个方法，作用是：取出前 n 行数据，默认是前 5 行。
        # .items() 是用于遍历 Series 或 DataFrame 的方法，它会返回每一项的 (index, value)
        for i, (product, sales) in enumerate(product_sales.head().items(), 1):
            result += f"{i}. {product}: ¥{sales:,.2f}\n"
        
        result += "\n热门品类TOP5:\n"
        for i, (category, sales) in enumerate(category_sales.head().items(), 1):
            result += f"{i}. {category}: ¥{sales:,.2f}\n"
        
        return result
    
    def _regional_analysis(self) -> str:
        """地区分析"""
        if self.df is None:
            return "数据未加载"
        
        regional_sales = self.df.groupby('region')['total_amount'].sum()
        regional_sales = regional_sales.sort_values(ascending=False)
        
        result = "地区销售分析:\n"
        for i, (region, sales) in enumerate(regional_sales.items(), 1):
            result += f"{i}. {region}: ¥{sales:,.2f}\n"
        
        return result
    
    def _customer_analysis(self) -> str:
        """客户分析"""
        if self.df is None:
            return "数据未加载"
        
        total_customers = self.df['user_id'].nunique()
        new_customers = self.df[self.df['is_new_customer'] == True]['user_id'].nunique()
        avg_satisfaction = self.df['satisfaction_score'].mean()
        
        result = "👥 客户分析:\n"
        result += f"- 总客户数: {total_customers}\n"
        result += f"- 新客户数: {new_customers}\n"
        result += f"- 新客户占比: {new_customers/total_customers*100:.1f}%\n"
        result += f"- 平均满意度: {avg_satisfaction:.2f}/5\n"
        
        return result
    
    def _general_analysis(self) -> str:
        """综合分析"""
        result = "综合销售分析:\n"
        result += self._sales_trend_analysis() + "\n"
        result += self._popular_products_analysis() + "\n"
        result += self._regional_analysis()
        
        return result

class PredictionTool(BaseTool):
    name: str = "sales_prediction"
    description: str = "基于历史数据预测未来销售趋势"
    args_schema: type = ToolInputSchema # 输入参数的格式定义
    csv_file_path: str = ""
    df: Optional[pd.DataFrame] = None

    # 接收一个 CSV 文件路径
    def set_csv_file_path(self, csv_file_path: str):
        self.csv_file_path = csv_file_path
        try:
            object.__setattr__(self, 'df', pd.read_csv(csv_file_path))
        except Exception as e:
            print(f"读取CSV文件失败: {e}")

    def _run(self, input: str) -> str:
        query = input
        try:
            if self.df is None:
                return "数据未加载"
            
            self.df['order_date'] = pd.to_datetime(self.df['order_date'])
            monthly_sales = self.df.groupby(self.df['order_date'].dt.to_period('M'))['total_amount'].sum()
            
            # 计算最近3个月的平均销售额
            recent_3_months = monthly_sales.tail(3) # .tail(n)：返回 DataFrame 或 Series 的最后 n 行数据
            avg_recent = recent_3_months.mean()
            
            # 计算增长率
            if len(monthly_sales) >= 2:
                # .iloc[-1]：最后一个元素
                growth_rate = ((monthly_sales.iloc[-1] - monthly_sales.iloc[-2]) / monthly_sales.iloc[-2]) * 100
            else:
                growth_rate = 0
            
            # 预测下月销售额
            predicted_sales = avg_recent * (1 + growth_rate / 100)
            
            result = "销售预测分析:\n"
            result += f"- 最近3个月平均销售额: ¥{avg_recent:,.2f}\n"
            result += f"- 月度增长率: {growth_rate:.1f}%\n"
            result += f"- 下月预测销售额: ¥{predicted_sales:,.2f}\n"
            
            if growth_rate > 0:
                result += "• 预测趋势: 📈 上升"
            elif growth_rate < 0:
                result += "• 预测趋势: 📉 下降"
            else:
                result += "• 预测趋势: ➡️ 平稳"
            
            return result
        except Exception as e:
            return f"预测过程中出现错误: {str(e)}"

class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "搜索互联网获取相关信息"
    args_schema: type = ToolInputSchema # 指定输入参数格式

    def _run(self, input: str) -> str:
        """处理实际的搜索任务"""
        query = input
        try:
            if search_tool:
                result = search_tool.get_search_summary(query)
                return f"网络搜索结果:\n{result}"
            else:
                return "网络搜索功能暂不可用（search_tool模块未找到）"
        except Exception as e:
            return f"搜索过程中出现错误: {str(e)}"

# 简化的React Agent的prompt模板
REACT_PROMPT = """You are a helpful assistant that can analyze sales data and provide insights.

                You have access to the following tools:
                {tools}

                Use the following format:
                Question: the input question
                Thought: I need to analyze what the user is asking for
                Action: the action to take, should be one of [{tool_names}]
                Action Input: the input to the action
                Observation: the result of the action
                Thought: I now know the final answer
                Final Answer: the final answer to the original input question

                Question: {input}
                {agent_scratchpad}
                """

class CSVAssistant:
    """CSV助手主类"""
    
    def __init__(self, csv_file_path: str):
        self.csv_file_path = csv_file_path
        self.sales_tool = SalesAnalysisTool() # 销售数据分析工具
        self.sales_tool.set_csv_file_path(csv_file_path)
        self.pred_tool = PredictionTool() # 未来销售趋势预测工具
        self.pred_tool.set_csv_file_path(csv_file_path)
        self.web_tool = WebSearchTool() # 联网搜索工具（获取外部信息）
        
        # 获取LLM配置
        if Config:
            llm_config = Config.get_llm_config()
        else:
            # 默认配置
            llm_config = {
                "temperature": 0.1,  # 降低温度以提高稳定性
                "max_tokens": 500,
                "model_name": "gpt-3.5-turbo-instruct"
            }
        
        # 初始化LLM
        try:
            self.llm = OpenAI(**llm_config)
        except Exception as e:
            print(f"LLM初始化失败: {e}")
            # 使用默认配置
            self.llm = OpenAI(temperature=0.1, max_tokens=500)
        
        # 初始化工具
        self.tools = [self.sales_tool, self.pred_tool, self.web_tool]
        
        # 初始化记忆（使用窗口记忆以避免token限制）
        try:
            # 使用 ConversationBufferWindowMemory 保留最近几轮对话记录
            self.memory = ConversationBufferWindowMemory(
                k=3,  # 多保留最近3轮对话
                memory_key="chat_history",
                return_messages=True
            )
        except Exception as e:
            print(f"内存初始化警告: {e}")
            self.memory = None
        
        # 创建prompt模板
        # 使用 PromptTemplate 动态生成完整的 prompt
        self.prompt = PromptTemplate(
            template=REACT_PROMPT,
            # agent_scratchpad 存储 Agent 在处理任务过程中逐步生成的中间思考步骤、采取的动作及其结果等信息。
            input_variables=["input", "agent_scratchpad"],
            partial_variables={
                "tools": "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools]),
                "tool_names": ", ".join([tool.name for tool in self.tools])
            }
        )
        
        # 创建ReAct Agent
        try:
            # create_react_agent 创建一个 ReAct 类型的智能代理
            self.agent = create_react_agent(self.llm, self.tools, self.prompt)
            # AgentExecutor 执行代理逻辑
            self.agent_executor = AgentExecutor(
                agent=self.agent,
                tools=self.tools,
                memory=self.memory if self.memory else None,
                verbose=False,  # 关闭verbose模式
                handle_parsing_errors=True,
                max_iterations=2,  # 减少最大迭代次数
                max_execution_time=10,  # 添加最大执行时间限制（秒）
                early_stopping_method="generate"  # 添加早期停止方法
            )
        except Exception as e:
            print(f"Agent创建失败: {e}")
            self.agent_executor = None
    
    def chat_with_tools(self, query: str) -> str:
        """
        结合本地分析和联网搜索
        尝试直接使用工具来回答问题
        如果失败或结果不理想，则使用 ReAct Agent 进行多轮推理
        如果 Agent 也失败，则降级到备用聊天方式（再次尝试工具）
        """
        try:
            # 先尝试直接使用工具，避免Agent复杂性
            result = self._direct_tool_usage(query)
            if result and "错误" not in result: # 返回结果中不含“错误”，则直接返回该结果
                return result
            
            # 如果直接工具使用失败，再尝试Agent
            if self.agent_executor is None:
                return self._fallback_chat(query)
            
            result = self.agent_executor.invoke({"input": query})
            output = result.get("output", "")
            
            # 检查是否是迭代限制错误
            if "iteration limit" in output.lower() or "time limit" in output.lower():
                return self._fallback_chat(query)
            
            return output if output else "没有获取到有效回应"
        except Exception as e:
            print(f"Agent执行失败: {e}")
            return self._fallback_chat(query)
    
    def _direct_tool_usage(self, query: str) -> str:
        """直接使用工具，避免Agent的复杂性"""
        query_lower = query.lower()
        # 优先判断是否是联网搜索
        if any(keyword in query_lower for keyword in ["联网", "网络", "search", "互联网"]):
            return self.web_tool._run(query)
        if any(keyword in query_lower for keyword in ["趋势", "trend", "分析", "analyze"]):
            return self.sales_tool._run(query)
        elif any(keyword in query_lower for keyword in ["预测", "predict", "forecast"]):
            return self.pred_tool._run(query)
        else:
            # 默认使用销售分析
            return self.sales_tool._run(query)
    
    def _fallback_chat(self, query: str) -> str:
        """备用对话方法，直接使用工具"""
        try:
            return self._direct_tool_usage(query)
        except Exception as e:
            return f"处理查询时出现错误: {str(e)}"