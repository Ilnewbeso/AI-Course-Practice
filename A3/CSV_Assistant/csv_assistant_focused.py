import pandas as pd # CSV数据处理
import numpy as np # 数值计算
import json # JSON处理
from datetime import datetime, timedelta # 日期时间处理
from typing import Any, Dict, Optional, Type, List # 类型提示
import os # 文件和路径处理
import streamlit as st # Streamlit用于Web应用
import plotly.express as px # Plotly用于数据可视化
import plotly.graph_objects as go
from pydantic import BaseModel, Field # Pydantic用于数据验证和模型定义
import tempfile
import warnings

# Langchain imports
from langchain_experimental.agents import create_csv_agent # 创建CSV专用代理
from langchain.agents import AgentType # 代理类型：枚举类型，指定代理使用的推理架构
from langchain_openai import OpenAI # OpenAI LLM
from langchain.tools import BaseTool # 所有自定义工具类的基类
from langchain.schema import BaseMessage # 基础消息类，包含角色（system/user/assistant）和内容。
from langchain.agents import initialize_agent # 初始化代理：根据提供的工具、LLM 和代理类型初始化运行时逻辑。
from langchain.memory import ConversationBufferMemory # 会话缓冲内存，实现多轮对话
from langchain.schema import AgentAction, AgentFinish
from langchain.agents import AgentExecutor, ZeroShotAgent

# 导入搜索工具
from search_tool import search_tool

# 导入配置
from config import Config

# 定义工具的输入模型
class CSVAnalysisToolInput(BaseModel):
    # pydantic.BaseModel 定义了一个输入结构，要求用户提供一个字符串，格式为：<csv文件路径>::<查询内容>
    input: str = Field(..., description="格式: <csv_file_path>::<query>")

class CSVAnalysisTool(BaseTool): # 继承自BaseTool
    """
    CSV数据分析工具
    分析CSV文件的结构、统计信息和数据质量。
    """

    name: str = "csv_analysis" # 工具名称
    description: str = "分析CSV数据的结构、统计信息和数据质量" # 工具描述
    args_schema: Type[BaseModel] = CSVAnalysisToolInput

    def _run(self, input: str) -> str: # 只接收一个 input 字符串
        try:
            # 添加输入验证
            if "::" not in input:
                return "输入格式错误，请使用格式: <csv_file_path>::<query>"
            
            parts = input.split("::", 1)
            if len(parts) != 2:
                return "输入格式错误，请使用格式: <csv_file_path>::<query>"
            
            csv_file_path, query = parts
            
            # 验证文件是否存在
            if not os.path.exists(csv_file_path):
                return f"文件不存在: {csv_file_path}"
            
            # 尝试读取CSV文件
            try:
                df = pd.read_csv(csv_file_path)
            except Exception as e:
                return f"读取CSV文件失败: {str(e)}"
            
            # 检查DataFrame是否为空
            if df.empty:
                return "CSV文件为空，无法进行分析"

            if "结构" in query or "列" in query or "字段" in query:
                return self._analyze_structure(df)
            elif "统计" in query or "描述" in query:
                return self._analyze_statistic(df)
            elif "数据质量" in query or "缺失" in query or "异常" in query:
                return self._analyze_data_quality(df)
            elif "数据类型" in query or "类型" in query:
                return self._analyze_data_types(df)
            else:
                return self._general_analysis(df)
        except Exception as e:
            return f"CSV分析过程中发生错误: {str(e)}"
    
    def _async_run(self, input: str) -> str:
        """异步版本的_run方法"""
        return self._run(input)
        
    def _analyze_structure(self, df: pd.DataFrame) -> str: # 私有方法，用于分析 CSV 文件的基本结构。
        """分析CSV数据结构"""

        # 初始化最终输出字符串 result，作为构建报告的基础
        result = "CSV数据分析结果:\n\n"
        result += f"总行数: {len(df):,}\n" # 总行数
        result += f"总列数: {len(df.columns):,}\n" # 总列数
        # 计算并添加 DataFrame 占用的内存大小（单位为 KB），保留两位小数
        # deep=True: 进行“深度”内存计算，即 统计实际对象内容所占内存
        memory_usage = df.memory_usage(deep=True).sum() / 1024
        result += f"内存使用: {memory_usage:.2f} KB\n\n"

        result += "列信息:\n"
        for i, col in enumerate(df.columns, 1): # 从 1 开始计数
            dtype = str(df[col].dtype) # 获取当前列的数据类型
            non_null = df[col].count() # 计算非空值的数量
            null_count = df[col].isnull().sum() # 计算空值的数量
            result += f"{i}. {col} ({dtype}) - 非空值: {non_null:,}, 空值: {null_count:,}\n"

        return result # 返回最终分析结果字符串
    
    def _analyze_statistic(self, df: pd.DataFrame) -> str:
        """分析CSV数据统计信息"""
        result = "CSV数据统计信息:\n\n" # 初始化一个字符串变量 result，用于拼接最终的统计结果输出内容

        # 数值列统计
        numeric_cols = df.select_dtypes(include=[np.number]).columns # 选择所有数值类型的列
        if len(numeric_cols) > 0:
            result += "数值列统计:\n"
            stats = df[numeric_cols].describe() # describe() 方法：快速生成数据的描述性统计信息
            for col in numeric_cols:
                result += f"列: {col}\n"
                # 添加安全检查，防止NaN值
                mean_val = stats[col]['mean']
                std_val = stats[col]['std']
                min_val = stats[col]['min']
                max_val = stats[col]['max']
                median_val = stats[col]['50%']

                # isna()判断一个值是否是“缺失值”（Not a Number），返回布尔值
                result += f"  - 平均值: {mean_val:.2f if not pd.isna(mean_val) else 'N/A'}\n"
                result += f"  - 标准差: {std_val:.2f if not pd.isna(std_val) else 'N/A'}\n"
                result += f"  - 最小值: {min_val:.2f if not pd.isna(min_val) else 'N/A'}\n"
                result += f"  - 最大值: {max_val:.2f if not pd.isna(max_val) else 'N/A'}\n"
                result += f"  - 中位数: {median_val:.2f if not pd.isna(median_val) else 'N/A'}\n\n"

        # 分类列统计
        categorical_cols = df.select_dtypes(include=['object']).columns # 选择所有分类（字符串）类型的列
        if len(categorical_cols) > 0:
            result += "分类列统计:\n"
            for col in categorical_cols:
                unique_count = df[col].nunique() # nunique() 获取当前列的唯一值数量
                result += f"{col}: {unique_count} 个唯一值\n"
                if unique_count <= 10: # 如果唯一值数量小于等于10，显示频率分布
                    try:
                        value_counts = df[col].value_counts().head(5) # value_counts() 统计各值出现次数
                        result += f"  前5个值: {dict(value_counts)}\n"
                    except Exception as e:
                        result += f"  无法获取值分布: {str(e)}\n"
                result += "\n"

        return result # 返回整个拼接好的分析结果字符串
    
    def _analyze_data_quality(self, df: pd.DataFrame) -> str:
        """分析CSV数据质量"""
        result = "CSV数据质量分析:\n\n"

        # 缺失值分析

        # df.isnull()：返回布尔型 DataFrame，表示每个单元格是否为 NaN
        missing_data = df.isnull().sum()
        missing_percentages = (missing_data / len(df)) * 100  # 计算缺失值百分比

        result += "缺失值分析:\n"
        has_missing = False # 初始化
        for col in df.columns:
            if missing_data[col] > 0:
                result += f"{col}: {missing_data[col]:,} 个缺失值 ({missing_percentages[col]:.2f}%)\n"
                has_missing = True # 如果有缺失值标记 has_missing = True

        if not has_missing:
            result += "没有缺失值。\n"

        # 重复值分析
        duplicates = df.duplicated().sum()  # 计算重复行的数量
        result += f"\n重复值分析:\n"
        result += f"重复行数: {duplicates:,} ({duplicates / len(df) * 100:.2f}%)\n"

        # 异常值分析
        numeric_cols = df.select_dtypes(include=[np.number]).columns # 筛选出所有数值类型的列
        if len(numeric_cols) > 0:
            result += "\n异常值检测(使用IQR方法):\n"
            for col in numeric_cols:
                try:
                    q1 = df[col].quantile(0.25)
                    q3 = df[col].quantile(0.75)
                    iqr = q3 - q1
                    
                    # 防止除零错误
                    if iqr == 0:
                        result += f"{col}: 无法检测异常值 (IQR为0)\n"
                        continue
                    
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    
                    # 使用布尔索引筛选出异常值
                    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                    result += f"{col}: {len(outliers)} 个异常值\n"
                except Exception as e:
                    result += f"{col}: 无法检测异常值 - {str(e)}\n"

        return result # 返回整个拼接好的数据质量分析结果字符串
    
    def _analyze_data_types(self, df: pd.DataFrame) -> str:
        """分析CSV数据类型"""
        result = "CSV数据类型分析:\n\n"

        type_counts = df.dtypes.value_counts()  # value_counts()：统计每种数据类型的出现次数
        result += "数据类型分布:\n"
        for dtype, count in type_counts.items():
            result += f"{dtype}: {count:,} 列\n"

        result += "\n各列数据类型:\n"
        for col in df.columns:
            dtype = df[col].dtype
            result += f"{col}: {dtype}\n"

        return result # 返回整个拼接好的数据类型分析结果字符串
    
    def _general_analysis(self, df: pd.DataFrame) -> str:
        """通用分析方法"""
        result = "CSV数据通用分析:\n\n"
        result += self._analyze_structure(df) + "\n" # 结构分析
        result += self._analyze_data_quality(df) + "\n" # 数据质量问题
        result += self._analyze_data_types(df) # 数据类型分析
        return result

class CSVInsightToolInput(BaseModel):
    input: str = Field(..., description="格式: <csv_file_path>::<query>")

class CSVInsightTool(BaseTool): # 继承自BaseTool
    """CSV数据洞察工具"""

    name: str = "csv_insight" # 工具名称
    description: str = "提供对CSV数据的深入洞察和分析" # 工具描述
    args_schema: Type[BaseModel] = CSVInsightToolInput

    def _run(self, input: str) -> str:
        try:
            # 添加输入验证
            if "::" not in input:
                return "输入格式错误，请使用格式: <csv_file_path>::<query>"
            
            parts = input.split("::", 1)
            if len(parts) != 2:
                return "输入格式错误，请使用格式: <csv_file_path>::<query>"
            
            csv_file_path, query = parts
            
            # 验证文件是否存在
            if not os.path.exists(csv_file_path):
                return f"文件不存在: {csv_file_path}"
            
            # 尝试读取CSV文件
            try:
                df = pd.read_csv(csv_file_path)
            except Exception as e:
                return f"读取CSV文件失败: {str(e)}"
            
            # 检查DataFrame是否为空
            if df.empty:
                return "CSV文件为空，无法进行洞察分析"

            if "洞察" in query or "发现" in query or "建议" in query:
                return self._generate_insights(df)
            elif "趋势" in query or "模式" in query:
                return self._analyze_patterns(df)
            elif "相关性" in query or "关系" in query:
                return self._analyze_correlations(df)
            else:
                return self._general_insights(df)
        except Exception as e:
            return f"CSV洞察分析过程中发生错误: {str(e)}"
    
    def _async_run(self, input: str) -> str:
        """异步版本的_run方法"""
        return self._run(input)
        
    def _generate_insights(self, df: pd.DataFrame) -> str:
        """生成CSV数据洞察"""
        result = "CSV数据洞察分析结果:\n\n"
        
        # 数据规模洞察
        result += "数据规模洞察:\n"
        result += f"这是一个包含 {len(df):,} 行和 {len(df.columns):,} 列的CSV文件。\n"

        # 数据类型洞察
        numeric_count = len(df.select_dtypes(include=[np.number]).columns) # 计算数值类型列的数量
        categorical_count = len(df.select_dtypes(include=['object']).columns) # 计算分类（字符串）类型列的数量
        result += f"数据类型洞察: 数值列: {numeric_count:,}, 分类列: {categorical_count:,}\n"

        # 数据质量洞察
        missing_total = df.isnull().sum().sum() # 计算缺失值总数
        total_cells = len(df) * len(df.columns)
        if missing_total > 0:
            completeness = ((total_cells - missing_total) / total_cells * 100)
            result += f"数据完整性: {completeness:.1f}%\n"
        else:
            result += "数据完整性: 100%\n"
        
        # 业务洞察 - 使用更灵活的列名匹配
        result += "\n业务洞察:\n"
        column_names_lower = [col.lower() for col in df.columns]
        
        # 检查时间相关列
        date_keywords = ['date', 'time', 'datetime', 'timestamp', 'created', 'updated']
        
        # 使用嵌套生成器表达式判断是否存在匹配
        # any(...)：如果其中任意一个为 True（即有一个列名包含了某个关键词），整个表达式就为 True
        if any(keyword in col_name for col_name in column_names_lower for keyword in date_keywords):
            result += "- 数据包含时间信息，可以进行时间序列分析\n"
        
        # 检查金额相关列
        amount_keywords = ['amount', 'price', 'cost', 'value', 'total', 'revenue', 'sales']
        if any(keyword in col_name for col_name in column_names_lower for keyword in amount_keywords):
            result += "- 数据包含金额信息，可以进行财务/销售分析\n"
        
        # 检查地域相关列
        location_keywords = ['region', 'location', 'city', 'country', 'state', 'address']
        if any(keyword in col_name for col_name in column_names_lower for keyword in location_keywords):
            result += "- 数据包含地域信息，可以进行地理分析\n"
        
        # 检查分类相关列
        category_keywords = ['category', 'type', 'class', 'group', 'segment']
        if any(keyword in col_name for col_name in column_names_lower for keyword in category_keywords):
            result += "- 数据包含分类信息，可以进行分组分析\n"

        return result
    
    def _analyze_patterns(self, df: pd.DataFrame) -> str:
        """分析数据模式"""
        result = "数据模式分析:\n\n"

        # 时间模式
        date_columns = [col for col in df.columns if any(keyword in col.lower() 
                       for keyword in ['date', 'time', 'datetime', 'timestamp'])]
        if date_columns:
            result += "时间模式:\n"
            for col in date_columns:
                try:
                    # 尝试转换为日期时间格式尝试将列转为 datetime64[ns] 类型，失败则返回 NaT（Not a Time）
                    date_series = pd.to_datetime(df[col], errors='coerce')
                    # dropna()：删除无效的时间值（即 NaT），保留有效部分
                    valid_dates = date_series.dropna()
                    
                    if len(valid_dates) > 0:
                        result += f"{col}: {valid_dates.min()} 到 {valid_dates.max()}\n"
                        time_span = (valid_dates.max() - valid_dates.min()).days
                        result += f"  时间跨度: {time_span} 天\n"
                    else:
                        result += f"{col}: 无有效日期数据\n"
                except Exception as e:
                    result += f"{col}: 无法解析为日期格式 - {str(e)}\n"

        # 数值模式
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            result += "\n数值模式:\n"
            for col in numeric_cols:
                try:
                    # 计算每列的偏度（Skewness）来判断其分布形状
                    col_data = df[col].dropna() # dropna() 确保只使用有效数据进行计算
                    if len(col_data) > 0:
                        skewness = col_data.skew()
                        if pd.isna(skewness):
                            result += f"{col}: 无法计算偏度\n"
                        else:
                            result += f"{col}: 偏度 {skewness:.2f}"
                            if abs(skewness) > 1:
                                result += " - 分布偏斜\n"
                            else:
                                result += " - 分布相对对称\n"
                    else:
                        result += f"{col}: 无有效数据\n"
                except Exception as e:
                    result += f"{col}: 计算偏度时出错 - {str(e)}\n"

        return result
    
    def _analyze_correlations(self, df: pd.DataFrame) -> str:
        """分析相关性"""
        result = "相关性分析:\n\n"

        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            try:
                # 计算相关性矩阵，排除NaN值
                corr_matrix = df[numeric_cols].corr()
                
                # 找强相关性
                strong_corr = []
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        # 通过位置（整数索引）访问 DataFrame 或 Series 中的数据的属性==获取第i行，第j列的值
                        corr_value = corr_matrix.iloc[i, j]
                        if not pd.isna(corr_value) and abs(corr_value) > 0.7:
                            # .corr()：默认使用皮尔逊相关系数计算每对数值列之间的相关性
                            strong_corr.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_value))

                if strong_corr:
                    result += "强相关性 (|r| > 0.7):\n"
                    for col1, col2, corr in strong_corr:
                        result += f"{col1} ↔ {col2}: {corr:.3f}\n"
                else:
                    result += "没有发现强相关性 (|r| > 0.7)\n"
            except Exception as e:
                result += f"计算相关性时出错: {str(e)}\n"
        else:
            result += "数值列不足，无法进行相关性分析\n"
        
        return result
        
    def _general_insights(self, df: pd.DataFrame) -> str:
        """综合洞察"""
        result = "CSV数据综合洞察:\n\n"
        result += self._generate_insights(df) + "\n" # 生成基础数据洞察
        result += self._analyze_patterns(df) + "\n" # 分析时间模式和数值分布
        result += self._analyze_correlations(df) # 分析数值列之间的相关性
        return result

class CSVAssistant:
    """CSV分析助手"""

    def __init__(self, csv_file_path: str):
        # 验证文件路径
        if not os.path.exists(csv_file_path):
            raise FileNotFoundError(f"CSV文件不存在: {csv_file_path}")
        
        self.csv_file_path = csv_file_path
        self.chat_history = []  # 初始化聊天历史

        # 获取LLM配置
        llm_config = Config.get_llm_config()

        # 初始化LLM
        self.llm = OpenAI(**llm_config)

        # 初始化CSV专用工具
        self.tools = [
            CSVAnalysisTool(),
            CSVInsightTool()
        ]

        # 初始化记忆
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            input_key="input",
            return_messages=True
        )

        # 创建CSV Agent
        try:
            self.csv_agent = create_csv_agent(
                self.llm,
                path=self.csv_file_path,
                verbose=True,
                agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                allow_dangerous_code=True
            )
        except Exception as e:
            print(f"创建CSV Agent时出错: {str(e)}")
            self.csv_agent = None

        # 创建带工具的Agent
        try:
            self.agent = initialize_agent(
                self.tools,
                self.llm,
                agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                verbose=True,
                memory=self.memory  # 添加记忆
            )
        except Exception as e:
            print(f"创建Agent时出错: {str(e)}")
            self.agent = None

    def query_csv(self, query: str) -> str:
        """使用CSV Agent查询数据"""
        if self.csv_agent is None:
            return "CSV Agent未正确初始化，无法执行查询"
        
        try:
            print(f"CSV Agent正在处理查询: {query}")
            response = self.csv_agent.run(query)
            return f"CSV查询结果:\n{response}"
        except Exception as e:
            return f"CSV查询过程中出现错误: {str(e)}"
    
    def analyze_csv(self, query: str, tool_type: str = "analysis") -> str:
        """
        直接调用Tool的run方法，支持多轮对话记忆。
        tool_type: "analysis"（结构/质量/统计）或 "insight"（洞察/建议）
        """
        try:
            input_str = f"{self.csv_file_path}::{query}"
            
            if tool_type == "insight":
                response = self.tools[1].run(input_str)
            else:
                response = self.tools[0].run(input_str)
            
            # 记录对话历史
            self.chat_history.append({"query": query, "response": response, "type": tool_type})
            
            return response
        except Exception as e:
            return f"CSV分析过程中出现错误: {str(e)}"
    
    def get_chat_history(self) -> str:
        """获取格式化的聊天历史"""
        if not self.chat_history:
            return "暂无对话历史"
        
        history_str = "对话历史:\n" + "="*50 + "\n"
        for i, chat in enumerate(self.chat_history, 1):
            history_str += f"\n第{i}轮对话 ({chat['type']}):\n"
            history_str += f"问题: {chat['query']}\n"
            history_str += f"回答: {chat['response']}\n"
            history_str += "-" * 30 + "\n"
        
        return history_str
        
    def get_csv_summary(self) -> str:
        """获取CSV文件的基本摘要信息"""
        try:
            df = pd.read_csv(self.csv_file_path)
            result = "CSV数据摘要:\n\n"
            result += f"文件路径: {self.csv_file_path}\n"
            result += f"数据规模: {len(df):,} 行 × {len(df.columns)} 列\n"
            result += f"列名: {', '.join(df.columns)}\n"
            result += f"数据类型:\n"
            for col, dtype in df.dtypes.items():
                result += f"  - {col}: {dtype}\n"
            
            # 添加基本统计信息
            memory_usage = df.memory_usage(deep=True).sum() / 1024
            result += f"内存使用: {memory_usage:.2f} KB\n"
            
            # 添加缺失值统计
            missing_count = df.isnull().sum().sum()
            if missing_count > 0:
                result += f"缺失值总数: {missing_count:,}\n"
            else:
                result += "无缺失值\n"
            
            return result
        except Exception as e:
            return f"获取CSV数据摘要时发生错误: {str(e)}"
    
    def clear_history(self):
        """清除对话历史"""
        self.chat_history = []
        if self.memory:
            self.memory.clear()