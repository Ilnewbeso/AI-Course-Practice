"""
项目配置文件
管理API密钥、基础设置和路径配置
"""

import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

class Config:
    """项目配置类，集中管理所有设置和API密钥"""

    # 项目根目录（根据你的实际情况修改）
    ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

    # FAQ 文本文件路径
    FAQ_FILE_PATH = os.getenv("FAQ_FILE_PATH", os.path.join(ROOT_DIR, "faq.txt"))

    # 向量数据库保存路径
    VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", os.path.join(ROOT_DIR, "embeddings", "faq_index"))

    # 本地嵌入模型路径
    LOCAL_EMBEDDING_MODEL_PATH = os.getenv("LOCAL_EMBEDDING_MODEL_PATH", os.path.join(ROOT_DIR, "models", "text2vec-base-chinese"))

    # LLM 模型相关配置
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

    MODEL_NAME = "deepseek-chat"  # 或者根据DeepSeek提供的模型名称调整
    TEMPERATURE = 0.0  # 回答更稳定

    @classmethod
    def validate(cls):
        """验证必要环境变量是否已配置"""
        missing = []
        
        # 验证 API 密钥
        if not cls.OPENAI_API_KEY and not cls.DEEPSEEK_API_KEY:
            missing.append("至少需要提供一个API KEY (OPENAI_API_KEY 或 DEEPSEEK_API_KEY)")
        
        # 验证路径是否存在
        if not os.path.exists(cls.LOCAL_EMBEDDING_MODEL_PATH):
            missing.append(f"找不到本地模型，请确认路径：{cls.LOCAL_EMBEDDING_MODEL_PATH}")
        if not os.path.exists(cls.FAQ_FILE_PATH):
            missing.append(f"找不到 FAQ 文件，请确认路径：{cls.FAQ_FILE_PATH}")

        if missing:
            print("⚠️ 缺少以下环境变量或路径，请检查 .env 文件和文件路径：")
            for key in missing:
                print(f"   - {key}")
            return False

        print("配置验证通过！")
        return True


if __name__ == "__main__":
    # 示例：测试配置验证功能
    Config.validate()