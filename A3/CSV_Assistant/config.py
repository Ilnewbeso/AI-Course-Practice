import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """配置类"""
    
    # DeepSeek API配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    
    # OpenAI API配置（备用）
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # 搜索API配置
    # 博查搜索API配置
    BOCHA_SEARCH_API_KEY = os.getenv("BOCHA_SEARCH_API_KEY")
    
    # 应用配置
    TEMPERATURE = 0.1
    MAX_TOKENS = 2000
    
    # 数据配置
    DEFAULT_CSV_FILE = "ecommerce_sales.csv"
    SAMPLE_DATA_RECORDS = 1000
    
    @classmethod
    def get_llm_config(cls):
        if cls.DEEPSEEK_API_KEY:
            return {
                "model_name": cls.DEEPSEEK_MODEL,
                "api_key": cls.DEEPSEEK_API_KEY,
                "base_url": "https://api.deepseek.com/beta",  # 必须是 /beta
                "temperature": cls.TEMPERATURE
            }
        # elif cls.OPENAI_API_KEY:
        #     return {
        #         "model_name": cls.OPENAI_MODEL,
        #         "api_key": cls.OPENAI_API_KEY,
        #         "temperature": cls.TEMPERATURE
        #     }
        else:
            raise ValueError("请在.env文件中配置DeepSeek密钥")
    
    @classmethod
    def validate_config(cls):
        """验证配置是否完整"""
        issues = []
        
        if not cls.DEEPSEEK_API_KEY and not cls.OPENAI_API_KEY:
            issues.append("未配置任何API密钥")
        else:
            if cls.DEEPSEEK_API_KEY:
                issues.append("DeepSeek API已配置")
            if cls.OPENAI_API_KEY:
                issues.append("OpenAI API已配置")
        
        # 检查搜索API配置
        if cls.BOCHA_SEARCH_API_KEY:
            issues.append("博查搜索API已配置")
        else:
            issues.append("博查搜索API未配置")
        
        return issues
    
    @classmethod
    def print_config_status(cls):
        """打印配置状态"""
        print("配置状态检查:")
        for issue in cls.validate_config():
            print(f"  {issue}")
        print() 