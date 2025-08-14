# deepseek_wrapper.py

from typing import Any, Dict, List, Mapping, Optional, Generator
from langchain.llms.base import LLM
from config import Config
import requests
import json

class DeepSeekLLM(LLM):
    """
    自定义 LLM 类，用于封装对 DeepSeek API 的调用。
    """
    model_name: str = Config.MODEL_NAME
    temperature: float = Config.TEMPERATURE
    api_key: str = Config.DEEPSEEK_API_KEY

    @property
    def _llm_type(self) -> str:
        return "custom"

    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        # 保留原有非流式调用方式
        url = "https://api.deepseek.com/v1/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
            "max_tokens": 200
        }

        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            result = response.json()
            reply = result['choices'][0]['message']['content']
            return reply
        else:
            raise Exception(f"请求失败，状态码：{response.status_code}, 错误信息：{response.text}")

    @property
    def _identifying_params(self) -> Mapping[str, Any]:
        return {"model_name": self.model_name, "temperature": self.temperature}

    @staticmethod
    def ask_deepseek(prompt: str, model_name: str = Config.MODEL_NAME, temperature: float = Config.TEMPERATURE, api_key: str = Config.DEEPSEEK_API_KEY) -> str:
        """
        静态方法，用于直接调用 DeepSeek API 获取回答（非流式）
        """
        url = "https://api.deepseek.com/v1/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": 200
        }

        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            result = response.json()
            reply = result['choices'][0]['message']['content']
            return reply.strip()
        else:
            raise Exception(f"请求失败，状态码：{response.status_code}, 错误信息：{response.text}")

    @staticmethod
    def ask_deepseek_stream(prompt: str, model_name: str = Config.MODEL_NAME, temperature: float = Config.TEMPERATURE, api_key: str = Config.DEEPSEEK_API_KEY) -> Generator[str, None, None]:
        """
        流式获取 DeepSeek 的回答，逐个 token 返回生成内容
        """
        url = "https://api.deepseek.com/v1/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": 200,
            "stream": True  # 开启流式输出
        }

        try:
            with requests.post(url, json=data, headers=headers, stream=True) as response:
                response.raise_for_status()
                
                # 按行读取流式数据
                for line in response.iter_lines(decode_unicode=True):
                    if line.strip():
                        # 处理 SSE 格式的数据
                        if line.startswith("data: "):
                            data_str = line[6:]  # 去掉 "data: " 前缀
                            
                            # 检查是否是结束标记
                            if data_str.strip() == "[DONE]":
                                break
                            
                            try:
                                # 解析 JSON 数据
                                chunk_data = json.loads(data_str)
                                
                                # 提取内容
                                if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                                    delta = chunk_data["choices"][0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield content
                                        
                            except json.JSONDecodeError as e:
                                # 如果解析失败，打印调试信息（可选）
                                print(f"JSON解析错误: {e}, 数据: {data_str[:100]}...")
                                continue
                            except Exception as e:
                                print(f"处理chunk时出错: {e}")
                                continue
                                
        except requests.exceptions.RequestException as e:
            print(f"请求异常: {e}")
            yield f"抱歉，网络请求出现问题: {str(e)}"
        except Exception as e:
            print(f"流式处理出错: {e}")
            yield f"抱歉，处理响应时出现问题: {str(e)}"