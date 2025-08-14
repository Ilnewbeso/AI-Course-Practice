# 整数：1, 2, 3
# 浮点数：1.5, 3.65, 8.9785
# 字符串："hello world", "想要自由大于想要世界"
# 列表：[1, 2, 3.698, "Hello", "像呼吸一样自然的释放"]
# 字典(相当于伪代码)：{"key":"value"} (键：值) eg.{"name": "ilnew", "age": 23}

# l例子：a = 1, b = 2.3
# name = "lihua"
# list1 = [1.59, '我获得了免费出国的机会', 'master of manifestation']
# dict1 = {"name" : "bob", "year" : 23, "list2" : [5, 9, "aaaaaa"], list1 : list1}

# 流程控制：条件语句 && 循环结构

# 函数：def 函数名(参数)：
#         函数体
#         return

a = 1
b = a + 1
c = b + 1

print(a)
print(b)
print(c)

a = True
b = False

print(a)
print(b)

# 与
and_result = a and b
print(and_result)

# 或
or_result = a or b
print(or_result)

# 非
not_result = not a
print(not_result)

a = "你好"
str1 = "hello world"
str2 = 'hello world'
str1_1 = """hello world"""
str2_1 = '''hellow world'''
str3 = f"hello {a} world"
str3_1 = f'''hello {a} world'''
str4 = 'tired \n world'

print(str1)
print(str1_1)
print(str2)
print(str2_1)
print(str3)
print(str3_1)
print(str4)

# 字典
dict1 = {"name" : "hlw", "age" : 12, "list1" : [1, 2, "12"]}
print(f'访问dict1的key是name的值{dict1['name']}')

# 列表
list1 = [1, 2.5, 'travelworld']
print(list1[0])
print(list1[1])
print(list1[2])
# 访问list里的内容就就相当于检索第几个元素，所以从0开始数








# 条件语句
number = 15
Remainder_result = number % 2
if Remainder_result ==0:
    print(f"{number}是偶数")
else:
    print(f"{number}是奇数")

score = 75
if score >= 90:
    print("优秀")
elif 80 <= score <90:
    print("良好")
elif 60 <= score <80:
    print("合格")
else:
    print("不合格")

# for循环
fruits = ["apple", "banana", "orange", 1, {"name" : "alice", "key" : 2}, {1, 2, 3, "love"}]
print("水果列表：")
for fruit in fruits:
    print(fruit)

str4 = "I Love You"
for char in str4:
    print(char)

# while循环
sum_result = 0
current_number = 1
while current_number <= 5:
    print(f"第{current_number}次执行")
    sum_result = sum_result + current_number
    current_number = current_number +1
    print(f"sum_result = {sum_result}, current_result = {current_number}")
print("1到5的和：", sum_result)





# 函数
# 创建函数： def关键字，函数名，括号，冒号
# def 函数名（参数列表）：
    # 函数体（执行特定任务的代码）
    # ...
    #return 返回值

# 基本函数结构：函数列表，函数体，return语句

def add_number(x, y):
    result = x + y
    return result

def diff_number(num1, num2):
    result = num1 - num2
    return result

res1 = add_number(1, 2)
res2 = diff_number(2, 1)
res3 = diff_number(num1 = 1, num2 = 2)

print(res1)
print(res2)
print(res3)

# 不同类型的参数： 位置参数，关键字参数
def sum_number(x):
    sum_result = 0
    current_number = 1
    while current_number <= x:
        # print(f"第{current_number}次执行")
        sum_result = sum_result + current_number
        current_number = current_number +1
        # print(f"sum_result = {sum_result}, current_result = {current_number}")
    return sum_result
print("1-5的和", sum_number(5))
print("1-10的和", sum_number(10))
print("1-100的和", sum_number(100))

# 单个返回值
def sum_list(x):
    list1 = x
    sum_result = 0
    for item in list1:
        sum_result += item
    return sum_result
print(sum_list([1, 2, 3, 4, 5]))

def re_list(list1, list2):
    list_total = list1 + list2
    return list_total
print(re_list([1, 1.5, '511', {"love" : "you"}], [2, 2, 2]))

# 多个返回值
def get_person_info():
    "返回一个人的姓名、年龄和职业"
    person_info = {"name" : "Alice",
                   "age" : 18,
                   "occupation" : "Engineer"}
    return person_info

info = get_person_info()
print("姓名:", info["name"])
print("年龄:", info["age"])
print("职业:", info["occupation"])





# 标准库
import math
num = 16.85
result_1 = math.ceil(num)
print(f"result is: {result_1} ")

import json as js

dict_1 = {"name" : "zzh"}
json_str = js.dumps(dict_1)
json_dict = js.loads(json_str)

print(dict_1)
print(json_str)
print(json_dict)

print(type(dict_1))
print(type(json_str))
print(type(json_dict))

print((dict_1), dict_1['name']) # dict[] == 访问字典中的键的值
print(json_str)
print(json_dict, json_dict['name'])







# 导入第三方或自建库
import module

nums = module.add_number(5, 11)
print(nums)


# 导入模块其他方式
# from模块 import 方法1，方法2
from module import add_number
nums = module.add_number(5, 11)
print(nums)








# 类
# class 类名
class Dog:
    # 构造方法，用于初始化对象的属性
    # 必须用__init__来定义
    def __init__(self, name, age):
        self.name = name
        self.age = age

    # 方法，展示狗的信息
    def display_info(self):
        print(f"{self.name} is {self.age} years old.")

# 从类Dog创建两个对象，实例化
dog1 = Dog("Bubby", 3)
dog2 = Dog("Happy", 5)

# 调用对象的方法
dog1.display_info()
dog2.display_info()

# 实例属性表示对象的状态
# 实例方法表示对象的行为







# 继承和多态

# 继承
class Animal:
    def speak(self):
        print("Animal speaks")

class Dog(Animal):
    def bark(self):
        print("Dog barks")

# 创建Dog类的实例
dog = Dog()
animal = Animal()

# 调用继承的方法
dog.speak()
animal.speak()

# 调用子类的方法
dog.bark()
# animal.bark() 父类无法调用子类的方法








# 多态
class Animal:
    def speak(self):
        print("Animal speaks")

class Dog(Animal):
    def speak(self):
        print("Dog barks")

class Cat(Animal):
    def speak(self):
        print("Cat meows")

dog = Dog()
cat = Cat()
dog.speak()
cat.speak()








# 异常处理
# 方法1：
try:
    a = 1 + 2
    b = 1 - 2
    c = 1 / 0
except Exception as err:
    print(err)
print(a, b)

# try:
#     # 可能引发异常的代码块
# except SomeException as e:
#     # 处理特定类型的异常
#     # 比如异常案例中的ZeroDivisionError
# except AnotherException as e:
#     # 处理另一种类型的异常
# except Exception as e:
#     # 处理其他所有类型的异常
# else:
#     # 如果没有异常发生时执行的代码模块
# finally:
#     # 无论是否发生异常，都会执行的代码块
def divide_numbers(x, y):
    try:
        result = x / y
        print (b)
        print(f"Result of division: {result}")
    except ZeroDivisionError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    else:
        print(f"no error occurred")
    finally:
        print("will run this code no matter what happens")
    
divide_numbers(10, 2)
divide_numbers(5, 0)

# 方法2：自定义异常
# 创建自定义异常类
class MyCustomError(Exception): # 这个异常类继承了Exception的类
    def __init__(self, message="This is a custom error."):
        self.message = message
        super().__init__(self.message)

# 使用自定义异常的函数
def raise_custom_error():
    raise MyCustomError("This is a specific error message.")

# 捕获自定义异常
try:
    raise_custom_error()
except MyCustomError as e:
    print(f"Caught a custom exception: {e}")
except Exception as e:
    print(f"Caught a general exception: {e}")







# 文件打开与关闭/读取与写入
# with open("example.txt", "r") as file: 只读

# with open("example.txt", "w") as file: 写入

# with open("example.txt", "a") as file: 追加

# with语句创建了一个上下文管理器，在代码快结束时自动关闭文件，无需调用close方法

try:
    with open("example.txt", "r") as file:
        content = file.read()
        print("file content:")
        print(content)

        lines = file.readlines()
        for line in lines:
            print(line.strip()) # strip方法用于移除行末尾的换行符

except FileNotFoundError as e:
    print("File not found")
except Exception as e:
    print(f"An error occurred: {e}")

try:
    with open("example.txt", "w") as file:
        file.write("This is a new content for the file.\n")
        lines = ["Line 1\n", "Line 2\n", "Line 3\n"]
        file.writelines(lines)
except Exception as e:
    print(f"An error occurred: {e}")

# 文件目录操作
# 1.检查文件是否存在
# 2.获取文件大小
# 3.列出目录内容
# 4.更改当前目录

# 文件删除：remove语句 重命名：rename语句

# 目录操作： os模块中的mkdir/rmdir方法来创建/删除目录

print("你是超级无敌幸运的人！")