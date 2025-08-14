#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API配置管理模块
用于安全地管理和加载LLM API配置信息
"""

import os
import json
from typing import List, Dict, Optional
from pathlib import Path

class ConfigManager:
    """配置管理器类"""
    
    def __init__(self):
        self.config_file = "OAI_CONFIG_LIST.json"
        self.env_file = ".env"
    
    def load_from_env(self) -> List[Dict]:
        """从环境变量加载配置（方法一：推荐）"""
        api_key = os.getenv('DEEPSEEK_API_KEY')
        base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        model = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')
        
        if not api_key:
            raise ValueError("请设置环境变量 DEEPSEEK_API_KEY")
        
        config_list = [
            {
                "model": model,
                "api_key": api_key,
                "base_url": base_url
            }
        ]
        
        print(f"从环境变量加载配置成功，使用模型: {model}")
        return config_list
    
    def load_from_file(self) -> List[Dict]:
        """从JSON文件加载配置（方法二）"""
        config_path = Path(self.config_file)
        
        if not config_path.exists():
            print(f"配置文件 {self.config_file} 不存在")
            return self._create_template_config()
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_list = json.load(f)
            
            # 验证配置
            if not self._validate_config(config_list):
                raise ValueError("配置文件格式不正确")
            
            print(f"从配置文件加载成功，共 {len(config_list)} 个配置")
            return config_list
            
        except json.JSONDecodeError as e:
            print(f"配置文件JSON格式错误: {e}")
            return []
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return []
    
    def _validate_config(self, config_list: List[Dict]) -> bool:
        """验证配置格式"""
        required_fields = ['model', 'api_key']
        
        for config in config_list:
            for field in required_fields:
                if field not in config or not config[field]:
                    print(f"配置缺少必要字段: {field}")
                    return False
        return True
    
    def _create_template_config(self) -> List[Dict]:
        """创建配置模板文件"""
        template_config = [
            {
                "model": "deepseek-chat",
                "api_key": "<your-deepseek-api-key-here>",
                "base_url": "https://api.deepseek.com/v1"
            },
            {
                "model": "deepseek-coder",
                "api_key": "<your-deepseek-api-key-here>",
                "base_url": "https://api.deepseek.com/v1"
            }
        ]
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(template_config, f, indent=4, ensure_ascii=False)
            print(f"已创建配置模板文件: {self.config_file}")
            print("请编辑该文件并填入你的API密钥")
        except Exception as e:
            print(f"创建模板文件失败: {e}")
        
        return []
    
    def create_env_template(self):
        """创建环境变量模板文件"""
        env_content = """# DeepSeek API 配置
DEEPSEEK_API_KEY=your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-coder

# 可选：其他配置
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_TIMEOUT=600
"""
        
        try:
            with open(self.env_file, 'w', encoding='utf-8') as f:
                f.write(env_content)
            print(f"已创建环境变量模板文件: {self.env_file}")
            print("请编辑 .env 文件并填入你的API密钥")
        except Exception as e:
            print(f"创建 .env 文件失败: {e}")
    
    def load_env_file(self):
        """加载 .env 文件到环境变量"""
        env_path = Path(self.env_file)
        if not env_path.exists():
            print(f".env 文件不存在，创建模板...")
            self.create_env_template()
            return
        
        try:
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
            print(".env 文件加载成功")
        except Exception as e:
            print(f"加载 .env 文件失败: {e}")
    
    def get_config(self, method: str = "env") -> List[Dict]:
        """
        获取配置信息
        
        Args:
            method: 加载方法 ("env" 或 "file")
        
        Returns:
            配置列表
        """
        if method == "env":
            # 先尝试加载 .env 文件
            self.load_env_file()
            return self.load_from_env()
        elif method == "file":
            return self.load_from_file()
        else:
            raise ValueError("method 参数必须是 'env' 或 'file'")
    
    def get_llm_config(self, method: str = "env") -> Dict:
        """
        获取 AutoGen 需要的 LLM 配置
        
        Args:
            method: 加载方法 ("env" 或 "file")
        
        Returns:
            LLM配置字典
        """
        config_list = self.get_config(method)
        
        if not config_list:
            raise ValueError("无法加载有效的配置")
        
        # 从环境变量获取其他配置参数
        temperature = float(os.getenv('DEEPSEEK_TEMPERATURE', '0.7'))
        timeout = int(os.getenv('DEEPSEEK_TIMEOUT', '600'))
        
        llm_config = {
            "config_list": config_list,
            "temperature": temperature,
            "timeout": timeout,
        }
        
        return llm_config

# 使用示例和测试函数
def test_config_manager():
    """测试配置管理器"""
    print("测试配置管理器...")
    
    config_manager = ConfigManager()
    
    try:
        # 测试环境变量方法
        print("\n--- 测试环境变量方法 ---")
        llm_config = config_manager.get_llm_config(method="env")
        print("环境变量配置加载成功")
        
    except Exception as e:
        print(f"环境变量方法失败: {e}")
        
        try:
            # 测试文件方法
            print("\n--- 测试文件方法 ---")
            llm_config = config_manager.get_llm_config(method="file")
            print("文件配置加载成功")
            
        except Exception as e:
            print(f"文件方法也失败: {e}")
            print("请检查配置设置")

if __name__ == "__main__":
    test_config_manager()