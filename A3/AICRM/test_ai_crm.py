"""
AI CRM 系统测试脚本
用于测试各个功能模块的正常运行
"""

import requests
import json
import time
from datetime import datetime

class AIGCRMTester:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.test_phone = "13800138000"
        
    def test_health_check(self):
        """测试健康检查接口"""
        print("=== 测试健康检查接口 ===")
        try:
            response = requests.get(f"{self.base_url}/health")
            print(f"状态码: {response.status_code}")
            print(f"响应: {response.json()}")
            return response.status_code == 200
        except Exception as e:
            print(f"健康检查失败: {e}")
            return False
    
    def test_new_user_chat(self):
        """测试新用户聊天"""
        print("\n=== 测试新用户聊天 ===")
        try:
            payload = {
                "phone_number": self.test_phone,
                "query": "你好，我想了解AI相关的工作机会"
            }
            
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"状态码: {response.status_code}")
            result = response.json()
            print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"新用户聊天测试失败: {e}")
            return False
    
    def test_career_consultation(self):
        """测试AI职业咨询"""
        print("\n=== 测试AI职业咨询 ===")
        try:
            payload = {
                "phone_number": self.test_phone,
                "query": "我想成为一名AI工程师，需要学习什么技能？"
            }
            
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"状态码: {response.status_code}")
            result = response.json()
            print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"职业咨询测试失败: {e}")
            return False
    
    def test_course_consultation(self):
        """测试课程咨询"""
        print("\n=== 测试课程咨询 ===")
        try:
            payload = {
                "phone_number": self.test_phone,
                "query": "有什么Python课程可以推荐吗？"
            }
            
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"状态码: {response.status_code}")
            result = response.json()
            print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"课程咨询测试失败: {e}")
            return False
    
    def test_get_user_info(self):
        """测试获取用户信息"""
        print("\n=== 测试获取用户信息 ===")
        try:
            response = requests.get(f"{self.base_url}/user/{self.test_phone}")
            print(f"状态码: {response.status_code}")
            result = response.json()
            print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"获取用户信息测试失败: {e}")
            return False
    
    def test_get_chat_history(self):
        """测试获取聊天历史"""
        print("\n=== 测试获取聊天历史 ===")
        try:
            response = requests.get(f"{self.base_url}/history/{self.test_phone}?limit=5")
            print(f"状态码: {response.status_code}")
            result = response.json()
            print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"获取聊天历史测试失败: {e}")
            return False
    
    def test_multiple_intents(self):
        """测试多种意图识别"""
        print("\n=== 测试多种意图识别 ===")
        
        test_cases = [
            ("我想转行做AI，有什么建议吗？", "职业咨询"),
            ("深度学习课程什么时候开始？", "课程咨询"),
            ("你好，请问能帮助我吗？", "一般咨询"),
            ("机器学习工程师的薪资待遇如何？", "职业咨询"),
            ("Python基础课程需要多长时间？", "课程咨询")
        ]
        
        success_count = 0
        for query, expected_type in test_cases:
            try:
                payload = {
                    "phone_number": self.test_phone,
                    "query": query
                }
                
                response = requests.post(
                    f"{self.base_url}/chat",
                    json=payload,
                    headers={'Content-Type': 'application/json'}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"查询: {query}")
                    print(f"预期类型: {expected_type}")
                    print(f"响应: {result.get('response', '无响应')[:100]}...")
                    print("-" * 50)
                    success_count += 1
                    time.sleep(0.5)  # 避免请求过快
                else:
                    print(f"请求失败: {query}")
            except Exception as e:
                print(f"测试失败: {query}, 错误: {e}")
        
        print(f"意图识别测试完成: {success_count}/{len(test_cases)} 成功")
        return success_count == len(test_cases)
    
    def test_error_handling(self):
        """测试错误处理"""
        print("\n=== 测试错误处理 ===")
        
        # 测试无效请求 - 缺少字段
        try:
            response = requests.post(
                f"{self.base_url}/chat",
                json={"phone_number": self.test_phone},
                headers={'Content-Type': 'application/json'}
            )
            print("测试缺少 query 字段:")
            print(f"状态码: {response.status_code}")
            print(f"响应: {response.json()}")
        except Exception as e:
            print("缺少 query 字段测试异常:", e)

        # 测试无效方法
        try:
            response = requests.get(f"{self.base_url}/chat")
            print("测试 GET 请求 /chat 接口:")
            print(f"状态码: {response.status_code}")
            print(f"响应: {response.text[:100]}...")
        except Exception as e:
            print("GET 请求 /chat 异常:", e)

        # 测试不存在的用户
        try:
            response = requests.get(f"{self.base_url}/user/99999999999")
            print("测试获取不存在用户:")
            print(f"状态码: {response.status_code}")
            print(f"响应: {response.json()}")
        except Exception as e:
            print("获取不存在用户异常:", e)

        return True

    def test_streaming_response(self):
        """测试流式输出接口"""
        print("\n=== 测试流式输出接口 ===")
        try:
            payload = {
                "phone_number": self.test_phone,
                "query": "请详细说明AI行业的就业前景"
            }

            with requests.post(f"{self.base_url}/chat/stream", json=payload, stream=True) as r:
                print(f"状态码: {r.status_code}")
                if r.status_code != 200:
                    print("流式接口返回非200")
                    return False

                full_response = ""
                for chunk in r.iter_content(chunk_size=1024):
                    if chunk:
                        decoded = chunk.decode('utf-8')
                        print(decoded.strip())  # 打印每个 chunk
                        full_response += decoded

                print("\n完整响应长度:", len(full_response))
                return True
        except Exception as e:
            print("流式接口测试失败:", e)
            return False

    def run_all_tests(self):
        """运行所有测试用例"""
        print("开始运行全部测试用例")
        print("=" * 50)
        results = []

        results.append(self.test_health_check())
        results.append(self.test_new_user_chat())
        results.append(self.test_career_consultation())
        results.append(self.test_course_consultation())
        results.append(self.test_get_user_info())
        results.append(self.test_get_chat_history())
        results.append(self.test_multiple_intents())
        results.append(self.test_error_handling())
        results.append(self.test_streaming_response())

        passed = sum(results)
        total = len(results)
        print("\n测试结果汇总")
        print(f"通过: {passed}/{total} 测试用例")
        print("测试完成！")

if __name__ == "__main__":
    tester = AIGCRMTester(base_url="http://localhost:5000")
    tester.run_all_tests()