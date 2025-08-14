# 题目1：安全的除法函数 任务要求：
# 编写一个名为safe_divide的函数，该函数接受两个参数并执行除法运算。 
# 在函数中使用try-except块来捕获除以零的错误（ZeroDivisionError），并在这种情况下返回None。 
# 确保该函数能够处理字符串和其他非数值类型作为输入，通过捕获TypeError异常来返回一条友好的错误消息。
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None
    except TypeError:
        return "错误: 输入必须是数值类型"


# 题目2：模块化异常处理 任务要求：
# 创建一个新模块，命名为data_validator 定义一个函数validate_number_input(input_data)，
# 该函数检查input_data是否为数字

# 如果input_data不是一个数字，使用try-except块捕获可能的ValueError或TypeError，
# 并抛出自定义异常InvalidNumberError。 

# 在主程序中导入data_validator模块，调用validate_number_input函数，
# 并处理InvalidNumberError异常，打印出一条友好的错误消息。
class InvalidNumberError(Exception):
    # 自定义异常类，用于表示无效的数字输入
    def __init__(self, message="输入不是有效的数字"):
        self.message = message
        super().__init__(self.message)

def validate_number_input(input_data):

    try:
        # 尝试将输入转换为浮点数
        number = float(input_data)
        return number
    except (ValueError, TypeError):
        # 如果转换失败，抛出自定义异常
        raise InvalidNumberError(f"'{input_data}'不是有效的数字")
    
# from data_validator import validate_number_input, InvalidNumberError

def process_input(value):
    # 处理输入并显示结果
    try:
        # 尝试验证输入是否为数字
        result = validate_number_input(value)
        print(f"验证成功: {value} 是一个有效的数字，值为 {result}")
        return result
    except InvalidNumberError as e:
        # 捕获并处理自定义异常
        print(f"验证失败: {e.message}")
        return None

     
def main():
    # 测试各种输入类型
    test_inputs = [
        42,        # 整数 - 应该成功
        "3.14",    # 字符串数字 - 应该成功
        "hello",   # 非数字字符串 - 应该失败
        [1, 2, 3], # 列表 - 应该失败
        None       # None值 - 应该失败
    ]
    
    print("开始测试数据验证...")
    print("-" * 40)
    
    for input_value in test_inputs:
        print(f"\n测试输入: {input_value} (类型: {type(input_value).__name__})")
        process_input(input_value)
    
    print("\n" + "-" * 40)
    print("测试完成")

# 如果直接运行此文件，则执行main函数
if __name__ == "__main__":
    main()



# 题目3：异常处理与类 任务要求：
# 定义一个名为UserProfile的类，其中包含用户的基本信息，如姓名（name）和年龄（age）。 
# 在设置年龄（age）的方法中，使用异常处理来确保年龄是一个正整数。
# 如果输入的年龄不是一个整数或小于0，抛出一个ValueError。 
# 编写一个脚本来创建UserProfile的实例，并使用try-except块来处理设置年龄时可能抛出的异常。
class UserProfile:
    def __init__(self, name, age=None):
        self._name = name
        self._age = None

        if age is not None:
            self.age = age
    
    @property
    def name(self):
        return self._name
    
    @name.setter
    def name(self, value):
        self._name = value
    
    @property
    def age(self):
        return self._age
    
    @age.setter
    def age(self, value):
        # 检查年龄是否为整数
        if not isinstance(value, int):
            raise ValueError("年龄必须是整数")
        if value < 0:
            raise ValueError("年龄不能为负数")
        self._age = value
    
    def __str__(self):
        age_str = str(self._age) if self._age is not None else "未设置"
        return f"用户: {self._name}, 年龄: {age_str}"


if __name__ == "__main__":
    try:
        user1 = UserProfile("张三", 25)
        print(f"创建成功: {user1}")
    except ValueError as e:
        print(f"创建失败: {e}")
    
    print("\n=== 测试非整数输入 ===")
    try:
        user2 = UserProfile("李四", "三十岁")
        print(f"创建成功: {user2}")
    except ValueError as e:
        print(f"创建失败: {e}")
    
    print("\n=== 测试负数输入 ===")
    try:
        user3 = UserProfile("王五", -5)
        print(f"创建成功: {user3}")
    except ValueError as e:
        print(f"创建失败: {e}")

    print("\n=== 测试后期设置年龄 ===")
    user4 = UserProfile("赵六")
    print(f"初始状态: {user4}")
    
    try:
        user4.age = 40
        print(f"设置年龄后: {user4}")
    except ValueError as e:
        print(f"设置年龄失败: {e}")
    
    try:
        user4.age = 0.5
        print(f"设置年龄后: {user4}")
    except ValueError as e:
        print(f"设置年龄失败: {e}")
        

# Python 中还有许多其他特殊方法，它们都遵循同样的命名约定（前后双下划线）：

# __repr__: 对象的官方字符串表示，用于调试
# __init__: 初始化新创建的对象
# __eq__: 定义 == 操作符的行为
# __len__: 定义 len() 函数的行为
# __add__: 定义 + 操作符的行为

# 总结来说，__str__ 的命名模式是固定的，这是 Python 语言规范的一部分，不能更改为 str(self) 或 def str(self):
# 这种命名约定使 Python 能够识别并在适当的时候自动调用这些特殊方法。



# 在Python中，self._age 中的下划线 _ 是一种命名约定，表示这个属性是"受保护的"（protected）。
# 这个下划线前缀有以下含义：

# 受保护属性：它表明 _age 是一个内部使用的属性，不应该被类外部直接访问。这只是一种约定，Python并不会真正阻止外部访问。
# 非公开API：下划线前缀表示这个属性不是类的公开API的一部分，可能在未来版本中更改，而不需要通知。
# 封装思想：这体现了面向对象编程中的封装概念，即类的内部实现细节应该对外部代码隐藏。

# 举个例子：
# pythonclass Person:
#     def __init__(self, age):
#         self._age = age  # 受保护属性
        
#     def get_age(self):
#         return self._age
        
#     def set_age(self, age):
#         if age >= 0:  # 可以添加验证逻辑
#             self._age = age
# 在这个例子中，不建议直接访问 person._age，而是应该使用 person.get_age() 和 person.set_age() 方法。这样做的好处是允许类在将来改变内部实现，同时保持外部接口不变。
# 需要注意的是，与双下划线 __ 不同，单下划线 _ 只是一种编程约定，而不是强制的访问控制机制。