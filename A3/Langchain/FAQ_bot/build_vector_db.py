# build_vector_db.py

from config import Config
from utils import load_faq_documents, create_vector_store

if not Config.validate():
    exit(1)

print("正在加载 FAQ 文档...")
documents = load_faq_documents()

print("正在创建向量数据库...")
db = create_vector_store(documents)

print("向量数据库已成功创建并保存到 embeddings/faq_index")