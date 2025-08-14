# 题目1：安全的除法函数
def safe_divide(a, b):
    """
    安全的除法函数，处理除零和类型错误
    :param a: 被除数
    :param b: 除数
    :return: 除法结果或错误信息
    """
    try:
        # 尝试将输入转换为浮点数
        num_a = float(a)
        num_b = float(b)
        # 执行除法运算
        return num_a / num_b
    except ZeroDivisionError:
        # 处理除零错误
        return None
    except (TypeError, ValueError):
        # 处理类型转换错误
        return "Error: Please input valid numbers"

# 题目2：模块化异常处理
class InvalidNumberError(Exception):
    """
    自定义异常类，用于处理无效数字输入
    """
    pass

def validate_number_input(input_data):
    """
    验证输入是否为有效数字
    :param input_data: 输入数据
    :return: 转换后的数字
    :raises InvalidNumberError: 当输入无效时抛出
    """
    try:
        # 尝试将输入转换为浮点数
        number = float(input_data)
        
        # 检查是否为有限数字
        if not float('-inf') < number < float('inf'):
            raise InvalidNumberError("输入必须是有限数字")
        return number
    except (ValueError, TypeError) as e:
        # 处理转换错误，抛出自定义异常
        raise InvalidNumberError(f"无效的数字输入：{input_data}") from e

# 题目3：异常处理与类
class UserProfile:
    """
    用户资料类，包含姓名和年龄信息
    """
    def __init__(self, name, age):
        """
        初始化用户资料
        :param name: 用户姓名
        :param age: 用户年龄
        """
        self.name = name
        self.set_age(age)  # 使用set_age方法设置年龄

    def set_age(self, age):
        """
        设置用户年龄，包含异常处理
        :param age: 年龄值
        :raises ValueError: 当年龄无效时抛出
        """
        try:
            # 尝试将年龄转换为整数
            age = int(age)
        except ValueError:
            # 处理非整数输入
            raise ValueError("年龄必须是一个整数")
        
        # 检查年龄是否为非负数
        if age < 0:
            raise ValueError("年龄必须是正整数")
        
        # 设置有效的年龄值
        self.age = age

def main():
    """
    主函数，演示所有功能
    """
    # 演示安全的除法函数
    print("=== 安全的除法函数演示 ===")
    print("10 / 2 =", safe_divide(10, 2))
    print("10 / 0 =", safe_divide(10, 0))
    print("'10' / '2' =", safe_divide('10', '2'))
    print("'abc' / '2' =", safe_divide('abc', '2'))
    
    # 演示数字验证
    print("\n=== 数字验证演示 ===")
    try:
        print("验证数字 '123':", validate_number_input('123'))
        print("验证数字 'abc':", validate_number_input('abc'))
    except InvalidNumberError as e:
        print("验证错误:", e)
    
    # 演示用户资料类
    print("\n=== 用户资料类演示 ===")
    try:
        name = input("请输入姓名：")
        age = input("请输入年龄：")
        user = UserProfile(name, age)
        print(f"用户 {user.name} 的年龄是 {user.age}")
    except ValueError as e:
        print("发生错误：", e)

if __name__ == "__main__":
    main() 