"""
统一搜索工具
整合博查API搜索功能
"""

import requests
import json
from typing import List, Dict, Optional
from config import Config

class SearchTool:
    """统一搜索工具 - 使用博查API"""
    
    def __init__(self):
        self.api_key = Config.BOCHA_SEARCH_API_KEY
        self.endpoint = "https://api.bochaai.com/v1/web-search"
        self.is_available = bool(self.api_key)
    
    def search(self, query: str, num_results: int = 5) -> Dict:
        """执行搜索并返回标准化结果"""
        
        # 检查 API 是否可用
        if not self.is_available:
            return {
                "success": False,
                "message": "博查API未配置",
                "results": []
            }
        
        try:
            # 输出正在执行的搜索内容，便于调试
            print(f"搜索查询: {query}")
            
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'query': query,
                'count': num_results,
                'summary': True
            }
            
            # 发送 HTTP POST 请求到博查AI的搜索端点
            response = requests.post(self.endpoint, headers=headers, json=data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                
                # 提取搜索结果
                # data：顶层字段，包含整个搜索请求的返回数据
                # webPages：表示“网页搜索结果”的集合
                # value：一个数组，包含多个网页搜索结果对象（每条记录有标题、链接、摘要等信息）
                if 'data' in result and 'webPages' in result['data'] and 'value' in result['data']['webPages']:
                    results = result['data']['webPages']['value']
                    print(f"搜索成功，找到 {len(results)} 条结果")
                    
                    return {
                        "success": True,
                        "message": f"搜索成功，获得{len(results)}个结果",
                        "results": results[:num_results]
                    }
                else:
                    print("无法识别API返回结构")
                    return {
                        "success": False,
                        "message": "API返回格式异常",
                        "results": []
                    }
                    
            elif response.status_code == 401:
                print("❌认证失败 - 请检查API密钥")
                return {
                    "success": False,
                    "message": "API密钥认证失败",
                    "results": []
                }
            elif response.status_code == 404:
                print("❌端点不存在")
                return {
                    "success": False,
                    "message": "API端点不存在",
                    "results": []
                }
            else:
                print(f"❌请求失败 - 状态码: {response.status_code}")
                return {
                    "success": False,
                    "message": f"API请求失败: {response.status_code}",
                    "results": []
                }
                
        except requests.exceptions.RequestException as e:
            print(f"❌网络请求错误: {e}")
            return {
                "success": False,
                "message": f"网络请求失败: {e}",
                "results": []
            }
        except Exception as e:
            print(f"❌搜索过程中出现错误: {e}")
            return {
                "success": False,
                "message": f"搜索失败: {e}",
                "results": []
            }
    
    def get_search_summary(self, query: str) -> str:
        """获取搜索摘要"""
        if not self.is_available:
            return "搜索功能不可用：请配置博查API密钥"
        
        search_result = self.search(query, num_results=3)
        
        if not search_result["success"]:
            return f"搜索失败: {search_result['message']}"
        
        results = search_result["results"]
        if not results:
            return "未找到相关信息"
        
        summary = f"关于'{query}'的搜索结果：\n\n"
        
        for i, result in enumerate(results, 1):
            # .get() 方法尝试从字典中提取字段，防止因字段缺失导致报错
            title = result.get('title', result.get('name', '无标题'))
            snippet = result.get('snippet', result.get('description', '无描述'))
            url = result.get('url', result.get('link', '无链接'))
            
            summary += f"{i}. {title}\n"
            summary += f"   {snippet}\n"
            if url and url != '无链接':
                summary += f"   链接: {url}\n"
            summary += "\n"
        
        return summary
    
    def is_ready(self) -> bool:
        """检查搜索工具是否可用"""
        return self.is_available

# 创建全局搜索工具实例
# search_tool = SearchTool() # 实例化一个 SearchTool 对象，并赋值给全局变量 search_tool

# def test_search_tool():
#     """测试搜索工具"""
#     print("统一搜索工具测试")
#     print("=" * 50)
    
#     if not search_tool.is_ready():
#         print("❌搜索工具未配置")
#         return
    
#     # 测试搜索
#     test_query = "Python编程语言"
#     print(f"测试查询: {test_query}")
    
#     result = search_tool.search(test_query, num_results=2)
#     print(f"搜索结果: {result['message']}")
    
#     if result['success'] and result['results']:
#         print("\n搜索结果预览:")
#         for i, item in enumerate(result['results'], 1):
#             title = item.get('title', '无标题')
#             print(f"  {i}. {title}")
    
#     # 测试摘要
#     print(f"\n搜索摘要测试:")
#     summary = search_tool.get_search_summary("人工智能")
#     print(summary[:200] + "..." if len(summary) > 200 else summary)


# if __name__ == "__main__":
#     test_search_tool() 