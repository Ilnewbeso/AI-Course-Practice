import os
import json
import sqlite3
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from flask import Flask, request, Response, jsonify
import openai
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import threading
import time
from dotenv import load_dotenv
import os
from flask import Flask, render_template, request
import deepseek
import requests
from dotenv import load_dotenv

# ========== 配置和初始化 ==========

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_crm.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Flask应用初始化
app = Flask(__name__)

# 全局配置
load_dotenv()  # 加载环境变量

class Config:
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
    DATABASE_PATH = 'ai_crm.db'
    VECTOR_STORE_PATH = 'vector_stores'
    MAX_HISTORY_LENGTH = 50

# ========== 数据库操作类 ==========

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_database() # 初始化数据库结构（创建表、插入默认数据等）
    
    def init_database(self):
        """初始化数据库表结构"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 创建用户信息表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    phone_number TEXT PRIMARY KEY,
                    user_name TEXT,
                    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_active TIMESTAMP,
                    user_profile TEXT
                )
            ''')
            
            # 创建聊天历史表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone_number TEXT,
                    message TEXT,
                    response TEXT,
                    intent_code INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (phone_number) REFERENCES users (phone_number)
                )
            ''')
            
            # 创建意图分类表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS intents (
                    code INTEGER PRIMARY KEY,
                    intent_name TEXT,
                    description TEXT,
                    keywords TEXT
                )
            ''')
            
            # 插入默认意图数据
            default_intents = [
                # 定义了三个默认意图类别，每个包含编号、名称、描述、关键词
                (1, 'AI职业咨询', 'AI相关职业规划和咨询', 'AI,人工智能,职业,工作,就业,发展'),
                (2, '课程咨询', '课程相关问题和咨询', '课程,学习,培训,教育,报名'),
                (3, '一般咨询', '其他一般性问题', '其他,帮助,咨询')
            ]
            
            # executemany 批量插入数据
            # 使用 INSERT OR REPLACE 以确保如果意图已存在则更新
            cursor.executemany('''
                INSERT OR REPLACE INTO intents (code, intent_name, description, keywords)
                VALUES (?, ?, ?, ?)
            ''', default_intents)
            
            conn.commit()
            logger.info("数据库初始化完成")
    
    def get_user_info(self, phone_number: str) -> Optional[Dict]:
        """获取用户信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM users WHERE phone_number = ?', # 使用占位符 ? 防止 SQL 注入
                (phone_number,)
            )
            row = cursor.fetchone() # fetchone() 只取一条结果
            if row:
                return {
                    'phone_number': row[0],
                    'user_name': row[1],
                    'registration_date': row[2],
                    'last_active': row[3],
                    'user_profile': row[4]
                }
        return None
    
    def create_user(self, phone_number: str, user_name: str = None) -> bool:
        """创建新用户"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (phone_number, user_name, last_active)
                    VALUES (?, ?, ?)
                ''', (phone_number, user_name, datetime.now()))
                conn.commit()
                logger.info(f"新用户创建成功: {phone_number}")
                return True
        except Exception as e:
            logger.error(f"创建用户失败: {e}")
            return False
    
    def get_chat_history(self, phone_number: str, limit: int = 10) -> List[Dict]:
        """获取聊天历史"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT message, response, intent_code, timestamp
                FROM chat_history
                WHERE phone_number = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (phone_number, limit))
            
            history = []
            for row in cursor.fetchall(): # fetchall() 获取所有结果
                # 将每条记录转换为字典格式
                history.append({
                    'message': row[0],# 使用 row[0] 等方式访问元组中的元素
                    'response': row[1],
                    'intent_code': row[2],
                    'timestamp': row[3]
                })
            return list(reversed(history)) # reversed(history) 用于将历史记录反转，确保最新的记录在前
    
    def save_chat_record(self, phone_number: str, message: str, response: str, intent_code: int):
        """保存聊天记录"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO chat_history (phone_number, message, response, intent_code)
                    VALUES (?, ?, ?, ?)
                ''', (phone_number, message, response, intent_code))
                
                # 更新用户最后活跃时间
                cursor.execute('''
                    UPDATE users SET last_active = ? WHERE phone_number = ?
                ''', (datetime.now(), phone_number))
                
                conn.commit()
        except Exception as e:
            logger.error(f"保存聊天记录失败: {e}")

# ========== 向量存储系统 ==========

class VectorStore:
    def __init__(self, store_name: str):
        self.store_name = store_name
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english') # 类型：TfidfVectorizer
        self.documents = []
        self.vectors = None
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """加载知识库数据, 根据 store_name 加载预设文档集，并完成向量化"""
        if self.store_name == "market":
            self.documents = [
                "AI工程师是目前最热门的职业之一，需要掌握机器学习、深度学习等技能",
                "数据科学家负责分析大数据，为企业决策提供支持",
                "产品经理需要了解AI技术，能够规划AI产品的发展方向",
                "AI算法工程师专注于开发和优化机器学习算法",
                "自然语言处理工程师专门处理文本和语言相关的AI任务"
            ]
        elif self.store_name == "course":
            self.documents = [
                "Python基础课程：学习Python编程语言基础语法和数据结构",
                "机器学习入门：介绍监督学习、无监督学习等基本概念",
                "深度学习实战：使用TensorFlow和PyTorch构建神经网络",
                "数据分析课程：学习数据清洗、可视化和统计分析",
                "AI项目实战：通过实际项目掌握AI开发全流程"
            ]

        # 如果有文档加载成功（即 self.documents 不为空）
        # 则使用 TfidfVectorizer 将其转换为 TF-IDF 向量。
        if self.documents:
            self.vectors = self.vectorizer.fit_transform(self.documents) # fit_transform()：对所有文档进行拟合并转换为稀疏矩阵形式的 TF-IDF 向量
            logger.info(f"{self.store_name}向量存储初始化完成，文档数量: {len(self.documents)}")
    
    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """在向量存储中搜索相关文档, 接收查询语句，返回最相似的 top-k 条文档及相似度分数"""
        if self.vectors is None or self.vectors.shape[0] == 0:
            return [] # 返回空列表表示没有可用的文档
        
        query_vector = self.vectorizer.transform([query]) # 使用之前训练好的 vectorizer 对用户输入的 query 进行 TF-IDF 向量化
        # cosine_similarity() 函数计算查询向量与所有文档向量之间的余弦相似度
        # .flatten()：将二维数组展平成一维数组，便于排序
        similarities = cosine_similarity(query_vector, self.vectors).flatten()
        
        # 获取最相似的文档
        ''' argsort()：返回按相似度升序排列的索引
            [-top_k:]：取最后 top_k 个索引，即相似度最高的 top_k 个文档
            [::-1]：将索引顺序反转，使得最相似的文档排在前面'''
        top_indices = similarities.argsort()[-top_k:][::-1]
        results = [] # 返回值:类型：List[Tuple[str, float]] 包含匹配文档及其相似度得分的列表
        
        for idx in top_indices:
            if similarities[idx] > 0.1:  # 相似度阈值 过滤掉不相关的文档
                results.append((self.documents[idx], similarities[idx])) # 将符合条件的文档和相似度打包为元组，加入 results 列表
        
        '''返回结果：
        [
            ("AI工程师是目前最热门的职业之一...", 0.75),
            ("AI算法工程师专注于开发和优化...", 0.68),
            ("数据科学家负责分析大数据...", 0.62)
        ]'''
        return results

# ========== 意图识别系统 ==========

# 一个“意图检测器”，用于识别用户输入语句中表达的主要意图
class IntentDetector:
    # db_manager: DatabaseManager(类型)：传入一个数据库管理器对象，用于访问数据库中的意图关键词信息。
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.intent_keywords = self._load_intent_keywords() # self._load_intent_keywords()：私有方法，用于从数据库中加载所有意图的关键词
    
    # 存储意图编号与对应关键词列表的映射关系，如 {1: ['AI', '人工智能'], ...}
    def _load_intent_keywords(self) -> Dict[int, List[str]]:
        """加载意图关键词
        从数据库表 intents 中读取每条意图记录的编号 code 和对应的关键词字符串 keywords_str。
        将关键词字符串按逗号 ',' 分割成关键词列表，并保存到字典中。"""
        keywords_map = {}
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT code, keywords FROM intents')
            for code, keywords_str in cursor.fetchall():
                keywords_map[code] = keywords_str.split(',')
        """示例数据结构返回值：
            {
                1: ['AI', '人工智能', '职业', '工作', '就业', '发展'],
                2: ['课程', '学习', '培训', '教育', '报名'],
                3: ['其他', '帮助', '咨询']
            }"""
        return keywords_map
        
    def detect_intent(self, query: str) -> int:
        """检测用户意图"""
        query_lower = query.lower() # 查询语句统一转为小写，避免大小写影响匹配
        intent_scores = {} # 记录每个意图的匹配得分，例如 {1: 2, 2: 1}
        
        """核心逻辑：
           遍历每一个意图编号及其对应的关键词列表；
           对于每个关键词，检查它是否出现在用户输入中；
           如果出现，则给该意图加一分；
           最终得到一个意图编号与得分的映射表。"""
        for intent_code, keywords in self.intent_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword.lower() in query_lower:
                    score += 1
            intent_scores[intent_code] = score
        
        # 返回得分最高的意图，默认为一般咨询
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            return best_intent if intent_scores[best_intent] > 0 else 3
        return 3

# ========== 响应生成系统 ==========

class ResponseGenerator:
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")  # 从环境变量中获取 DeepSeek API 密钥
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY environment variable is not set.")       
        self.api_url = "https://api.deepseek.com/v1/chat/completions"  # DeepSeek API URL

    def generate_response(self, query: str, intent_code: int, context: str = "") -> str:
        """生成响应"""
        if intent_code == 1:  # AI职业咨询
            prompt = self._create_prompt_career(query, context)
        elif intent_code == 2:  # 课程咨询
            prompt = self._create_prompt_course(query, context)
        else:  # 一般咨询
            prompt = self._create_prompt_general(query)

        return self._call_deepseek_api(prompt)

    def _create_prompt_career(self, query: str, context: str) -> str:
        base_prompt = "关于AI职业发展，我建议您："
        if context:
            return f"{base_prompt}\n\n{context}\n\n如果您需要更详细的职业规划建议，请提供具体信息。"
        return f"{base_prompt}\n\n1. 掌握Python编程基础\n2. 学习机器学习算法\n3. 积累项目经验\n4. 关注行业动态"

    def _create_prompt_course(self, query: str, context: str) -> str:
        base_prompt = "关于课程学习，我为您推荐："
        if context:
            return f"{base_prompt}\n\n{context}\n\n您可以根据自己的基础选择合适的课程开始学习。"
        return f"{base_prompt}\n\n我们有完整的AI学习路径，从基础到进阶，帮助您系统掌握AI技能。"

    def _create_prompt_general(self, query: str) -> str:
        return "感谢您的咨询！我是您的AI助手，可以帮您解答AI职业规划和课程学习相关的问题。请告诉我您想了解什么？"

    def _call_deepseek_api(self, prompt: str) -> str:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        payload = {
            "model": "deepseek-chat",  # 根据实际模型名称调整
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 500
        }
        try:
            response = requests.post(self.api_url, json=payload, headers=headers)
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                print(f"请求失败，状态码：{response.status_code}")
                print(response.text)
                return "抱歉，当前无法获取回复。请稍后再试。"
        except Exception as e:
            print(f"调用API时出错：{e}")
            return "网络异常，请检查您的连接后重试。"

# class ResponseGenerator:
#     def __init__(self):
#         # 初始化Deepseek客户端（实际使用时需要配置API密钥）
#         self.api_key = os.getenv("DEEPSEEK_API_KEY")
    
#     def generate_response(self, query: str, intent_code: int, context: str = "") -> str:
#         """生成响应"""
#         # 这里使用简单的模板响应，实际项目中可以集成OpenAI API
#         if intent_code == 1:  # AI职业咨询
#             return self._generate_career_response(query, context)
#         elif intent_code == 2:  # 课程咨询
#             return self._generate_course_response(query, context)
#         else:  # 一般咨询
#             return self._generate_general_response(query)
    
#     def _generate_career_response(self, query: str, context: str) -> str: # _generate_career_response: 私有方法
#         """生成职业咨询响应"""
#         base_response = "关于AI职业发展，我建议您："
#         # 如果有 context（例如从知识库检索出的课程信息），则将其加入回复
#         # 否则返回一个通用的课程介绍
#         if context:
#             return f"{base_response}\n\n{context}\n\n如果您需要更详细的职业规划建议，我可以为您提供个性化的指导。"
#         return f"{base_response}\n\n1. 掌握Python编程基础\n2. 学习机器学习算法\n3. 积累项目经验\n4. 关注行业动态"
    
#     def _generate_course_response(self, query: str, context: str) -> str:
#         """生成课程咨询响应"""
#         base_response = "关于课程学习，我为您推荐："
#         if context:
#             return f"{base_response}\n\n{context}\n\n您可以根据自己的基础选择合适的课程开始学习。"
#         return f"{base_response}\n\n我们有完整的AI学习路径，从基础到进阶，帮助您系统掌握AI技能。"
    
#     def _generate_general_response(self, query: str) -> str:
#         """生成一般响应"""
#         return "感谢您的咨询！我是您的AI助手，可以帮您解答AI职业规划和课程学习相关的问题。请告诉我您想了解什么？"

# ========== Function Calling工具定义 ==========

class FunctionCallingTools: # 集中定义多个可以供 AI 模型使用的外部函数接口。
    """Function Calling工具集合"""
    
    @staticmethod
    def get_user_profile(phone_number: str) -> Dict: # 静态方法
        """获取用户档案工具"""
        return {
            "name": "get_user_profile", # 工具名称
            "description": "获取指定用户的详细档案信息", # 工具描述
            "parameters": { # 参数定义对象
                "type": "object",
                "properties": {
                    "phone_number": {
                        "type": "string",
                        "description": "用户手机号码"
                    }
                },
                "required": ["phone_number"]
            }
        }
    
    '''示例调用：
        当 AI 需要查询某位用户的资料时，可能会生成如下调用指令：
        {
        "name": "get_user_profile",
        "arguments": {
            "phone_number": "13800138000"
        }
        }'''
    
    @staticmethod
    def search_courses(keywords: str) -> Dict:
        """搜索课程工具"""
        return {
            "name": "search_courses",
            "description": "根据关键词搜索相关课程",
            "parameters": {
                "type": "object",
                "properties": {
                    "keywords": {
                        "type": "string",
                        "description": "搜索关键词"
                    }
                },
                "required": ["keywords"]
            }
        }
    
    @staticmethod
    def get_career_advice(field: str, experience_level: str) -> Dict:
        """获取职业建议工具"""
        return {
            "name": "get_career_advice",
            "description": "根据领域和经验水平提供职业建议",
            "parameters": {
                "type": "object",
                "properties": {
                    "field": {
                        "type": "string",
                        "description": "职业领域"
                    },
                    "experience_level": {
                        "type": "string",
                        "description": "经验水平"
                    }
                },
                "required": ["field", "experience_level"]
            }
        }

# ========== 主要业务逻辑类 ==========

class SeaChatInterview: # 封装了从用户输入到最终输出回复的完整流程
    def __init__(self):
        self.db_manager = DatabaseManager(Config.DATABASE_PATH) # 功能：创建表、读写用户信息、保存聊天记录等
        self.intent_detector = IntentDetector(self.db_manager) # 分析用户输入文本，识别其意图（如职业咨询、课程咨询、通用问题）
        self.response_generator = ResponseGenerator() # 根据意图和上下文生成自然语言回复（可能是模板式或大模型生成）
        self.market_vectorstore = VectorStore("market") # 向量存储，用于存储和检索市场相关的知识库内容
        self.course_vectorstore = VectorStore("course") # 通过语义相似度搜索相关文档内容，为回答提供依据
        self.function_tools = FunctionCallingTools() # 在需要时调用外部服务获取数据（如获取用户档案、搜索课程、提供职业建议）
        self.user_contexts = {}  # 存储用户上下文
        logger.info("SeaChatInterview系统初始化完成")
    
    def process_interview(self, phone_number: str, query: str) -> str:
        """处理访谈的主函数"""
        try:
            # 连接数据库并获取聊天历史
            user_info = self.db_manager.get_user_info(phone_number)
            
            # 判断是新用户还是已有用户
            if not user_info:
                self.db_manager.create_user(phone_number)
                response = "您好！欢迎使用AI职业咨询系统！我可以为您提供AI职业规划和课程学习的专业建议。请问您想了解什么？"
                self.db_manager.save_chat_record(phone_number, query, response, 3)
                return response
            
            # 获取聊天历史
            chat_history = self.db_manager.get_chat_history(phone_number, 5)
            
            # 分析用户查询，确定意图编号
            intent_code = self.intent_detector.detect_intent(query)
            logger.info(f"用户 {phone_number} 查询意图: {intent_code}")
            
            # 根据意图编号处理查询
            # 如果是职业/课程咨询：
            # 使用对应的向量数据库搜索相似文档；
            # 将结果拼接成上下文字符串；
            # 提供给响应生成器，辅助生成更准确的回答。
            context = ""
            if intent_code == 1:  # AI职业咨询
                search_results = self.market_vectorstore.search(query, top_k=2)
                context = "\n".join([doc for doc, score in search_results])
            elif intent_code == 2:  # 课程咨询
                search_results = self.course_vectorstore.search(query, top_k=2)
                context = "\n".join([doc for doc, score in search_results])
            
            # 调用响应生成器生成最终响应
            response = self.response_generator.generate_response(query, intent_code, context)
            
            # 保存聊天记录
            self.db_manager.save_chat_record(phone_number, query, response, intent_code)
            
            return response
        
        except Exception as e:
            logger.error(f"处理访谈时发生错误: {e}")
            return "抱歉，系统暂时出现问题，请稍后再试。"
        
    def stream_interview(self, phone_number: str, query: str):
        """以流式方式生成回答"""
        logger.info(f"收到用户 {phone_number} 的流式查询: {query}")
        
        # 获取或初始化用户上下文
        context = self.user_contexts.get(phone_number, {})
        
        # 分析用户意图
        intent = self.intent_detector.detect_intent(query)
        logger.info(f"识别到用户意图: {intent}")
        
        # 模拟分块输出的回答
        if intent == "AI职业咨询":
            context["last_intent"] = intent
            self.user_contexts[phone_number] = context
            
            # 使用向量数据库查找相关知识库内容
            knowledge = self.market_vectorstore.search(query, top_k=1)
            
            # 流式生成回复
            response = self.response_generator.generate_career_advice(query, knowledge)
            
        elif intent == "课程咨询":
            context["last_intent"] = intent
            self.user_contexts[phone_number] = context
            
            # 使用向量数据库查找相关课程信息
            knowledge = self.course_vectorstore.search(query, top_k=1)
            
            # 流式生成回复
            response = self.response_generator.generate_course_info(query, knowledge)
            
        else:
            # 通用对话
            response = self.response_generator.generate_general_response(query)

        # 将完整回答拆分为小块模拟流式输出
        for i in range(0, len(response), 5):  # 每次输出5个字符
            yield response[i:i+5]
            time.sleep(0.1)  # 模拟延迟

        # 保存聊天记录
        self.db_manager.save_chat_history(phone_number, query, response)


# ========== Flask API接口 ==========

# 全局实例
sea_chat = SeaChatInterview()

@app.route('/chat', methods=['POST'])
def chat_api():
    """处理聊天请求的API接口
    功能：接收用户输入的问题，调用 AI 系统处理后返回完整的回答"""
    try:
        # 解析传入的JSON请求
        data = request.get_json() # 从 HTTP 请求中提取 JSON 数据
        
        # 验证请求数据
        if not data or 'phone_number' not in data or 'query' not in data:
            return jsonify({
                'success': False,
                'error': '请求格式错误，需要phone_number和query字段'
            }), 400
        
        phone_number = data['phone_number']
        query = data['query']
        
        # 处理聊天请求
        # # 提取手机号和用户问题内容
        response = sea_chat.process_interview(phone_number, query) # 调用process_interview()方法进行意图识别、知识库检索、AI 回答生成等操作
        
        # 返回响应
        return jsonify({
            'success': True,
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"API请求处理错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误'
        }), 500

@app.route('/chat/stream', methods=['POST'], endpoint='chat_stream_api')
def chat_stream_api():
    """流式聊天API接口"""
    try:
        data = request.get_json()
        if not data or 'phone_number' not in data or 'query' not in data:
            return jsonify({
                'success': False,
                'error': '请求格式错误，需要phone_number和query字段'
            }), 400

        phone_number = data['phone_number']
        query = data['query']

        # 返回流式响应
        def generate(): # 生成器函数 generate()，用于逐块读取 AI 回复内容
            for token in sea_chat.stream_interview(phone_number, query):
                yield f"data: {token}\n\n"  # yield 输出一个 SSE 协议的数据块

        return Response(generate(), mimetype='text/event-stream')

    except Exception as e:
        logger.error(f"流式API请求处理错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误'
        }), 500

@app.route('/user/<phone_number>', methods=['GET'])
def get_user_info_api(phone_number: str):
    """获取用户信息API"""
    try:
        user_info = sea_chat.db_manager.get_user_info(phone_number) # 调用数据库管理器的 get_user_info() 方法
        if user_info:
            return jsonify({
                'success': True,
                'user_info': user_info
            })
        else:
            return jsonify({
                'success': False,
                'error': '用户不存在'
            }), 404
    except Exception as e:
        logger.error(f"获取用户信息错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误'
        }), 500

@app.route('/history/<phone_number>', methods=['GET'])
def get_chat_history_api(phone_number: str):
    """获取聊天历史API"""
    try:
        # 支持通过 URL 参数 `?limit=20` 设置返回记录条数，默认是 10 条
        limit = request.args.get('limit', 10, type=int)
        history = sea_chat.db_manager.get_chat_history(phone_number, limit)
        return jsonify({
            'success': True,
            'chat_history': history
        })
    except Exception as e:
        logger.error(f"获取聊天历史错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口，用于监控服务是否正常运行，适用于运维或部署时的状态检测"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

# 渲染前端页面，比如你提供的那个 HTML 文件
@app.route('/')
def index():
    return render_template('index.html')

# ========== 向量数据库管理 ==========

class VectorDatabaseManager:
    """向量数据库管理器，通常用于 AI 应用中对文本进行语义检索（如意图识别、知识匹配等）"""
    
    def __init__(self):
        self.market_store = VectorStore("market")
        self.course_store = VectorStore("course")
    
    def add_document(self, store_name: str, document: str):
        """添加文档到向量存储"""
        if store_name == "market":
            self.market_store.documents.append(document) # 将文档追加到 documents 列表
            self.market_store.vectors = self.market_store.vectorizer.fit_transform(
                self.market_store.documents
            ) # 使用 vectorizer 对所有文档重新训练并生成新的向量矩阵
        elif store_name == "course":
            self.course_store.documents.append(document)
            self.course_store.vectors = self.course_store.vectorizer.fit_transform(
                self.course_store.documents
            )
        logger.info(f"文档已添加到 {store_name} 向量存储")
    
    def update_vector_store(self, store_name: str, documents: List[str]):
        """更新向量存储"""
        if store_name == "market":
            self.market_store.documents = documents # 将新的文档列表赋值给 documents
            # 使用 vectorizer 对所有文档重新训练并生成新的向量矩阵
            # fit_transform()：对所有文档进行拟合并转换为稀疏矩阵形式的 TF-IDF 向量
            self.market_store.vectors = self.market_store.vectorizer.fit_transform(documents)
        elif store_name == "course":
            self.course_store.documents = documents
            self.course_store.vectors = self.course_store.vectorizer.fit_transform(documents)
        logger.info(f"{store_name} 向量存储已更新")

# ========== 系统启动和配置 ==========

def initialize_system():
    """初始化系统"""
    logger.info("正在初始化AI CRM系统...")
    
    # 创建必要的目录
    os.makedirs(Config.VECTOR_STORE_PATH, exist_ok=True)
    
    # 初始化数据库
    db_manager = DatabaseManager(Config.DATABASE_PATH)
    
    logger.info("AI CRM系统初始化完成")

if __name__ == '__main__':
    # 加载.env文件中的环境变量
    load_dotenv()

    # 初始化系统
    initialize_system()
    
    # 启动Flask应用
    logger.info("启动AI CRM Flask应用...")
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )