# 题目2：算术运算 给定变量 a = 10 和 b = 3，请计算并打印以下表达式的结果：
a = 10
b = 3
print(a + b)
print(a - b)
print(a * b)
print(a / b)
print(a // b)
print(a % b)
print(a ** b)


# 题目3：比较和逻辑运算符 假设有变量 x = 5 和 y = 8，
# 请对以下表达式进行评估，
# 并判断其为True还是False。
x = 5
y = 8
print(x == y)
print(x != y)
print(x > y)
print(x < y)
print(x >= 5 and y < 10)
print(x <= 5 or y > 10)
print(not(x == 5))


# 题目4：字符串操作 给定字符串 s = "Hello, Python!"，请完成以下任务：
s = 'Hello, Python!'
print(len(s)) # 打印字符串 s 的长度。
print(s[0]) # 使用索引获取字符串的第一个字符和最后一个字符。
print(s[13])
reversed_s = s[::-1] # 使用切片方法将字符串倒序打印。
print(reversed_s)
print(s.split(',')) #使用 split 方法分割字符串，以 , 为分隔符。

# 切片方法
# 切片的语法为 [start:stop:step]
# 省略索引：省略 start 或 stop 时，默认从头开始或到结尾。
# 负数索引：支持负数索引，从序列末尾开始计数。
# 步长为负：步长为负时，表示反向切片。
aList = ['A', 'B', 'C', 'D', 'E', 'F']
print(aList[0:4]) # 输出 ['A', 'B', 'C', 'D']
print(aList[:5]) # 输出 ['A', 'B', 'C', 'D', 'E']
print(aList[2:]) # 输出 ['C', 'D', 'E', 'F']
print(aList[:]) # 输出 ['A', 'B', 'C', 'D', 'E', 'F']
print(aList[::2]) # 输出 ['A', 'C', 'E']
print(aList[::-1]) # 输出 ['F', 'E', 'D', 'C', 'B', 'A']


# 题目5：列表操作
list = [1, 2, 3, 4, 5] 
list.append(6)
print(list) # 向列表末尾添加元素 6。
del list[2] # 从列表中删除元素 3。
print(list) 
print(list[1]) # 打印列表的第二个元素。
print(list[:2]) # 使用切片获取列表的前三个元素


# 题目6：if-else 条件判断 给定一个变量 score，代表学生的成绩。
# 请编写一个程序，按照以下标准输出学生的等级：
score = 75
if score >= 90:
    print("A")
elif 80<= score <90:
    print("B")
elif 70<= score <80:
    print("C")
elif 60 <= score <70:
    print("D")
elif score < 60:
    print("F")


# 题目7：for 循环使用 给定一个列表 numbers = [1, 2, 3, 4, 5]，
# 使用 for 循环遍历这个列表，并打印每个元素的平方值。
numbers = [1, 2, 3, 4, 5]
for i in numbers:
    print(i ** 2)


# 题目8：使用 while 循环 编写一个使用 while 循环的程序，
# 从1打印到10，包括1和10。
i= 1
while i <= 10:
    print(i)
    i += 1


# 题目9：嵌套 if 和 for 循环 给定一个列表 nums = [10, 20, 30, 40, 50]，
# 使用 for 循环遍历这个列表。对于每个元素，如果它是偶数，则打印 "偶数" 和该数字；
# 否则，打印 "奇数" 和该数字。
nums = [10, 20, 30, 40, 50]
for item in nums:
    if item % 2 == 0:
        print(f"偶数,{item}")
    else:
        print(f"奇数 {item}")


# 题目10：while 循环与 if-else 结合 编写一个程序，
# 从1开始数数，使用 while 循环直到100，包括100。
# 对于每个数字：
# 如果数字能被3整除，打印 "Fizz"。
# 如果数字能被5整除，打印 "Buzz"。
# 如果数字同时被3和5整除，打印 "FizzBuzz"。
# 否则，打印这个数字。
start = 1
end = 100
while start <= end:
    if start % 15 == 0:
        print("FizzBuzz")
    elif start % 3 == 0:
        print("Fizz")
    elif start % 5 == 0:
        print("Buzz")
    else:
        print(start)
    start += 1


# 题目11：综合应用 编写一个程序，要求用户输入一个正整数 n。
# 然后使用 for 循环或 while 循环输出从1到 n 的所有正整数的倒序列表。
# 例如，如果用户输入 5，程序应该打印 5, 4, 3, 2, 1。
n = int(input("请输入正整数n: "))
for num in range(n, 0, -1):
    print(num, end = ',' if num > 1 else '\n')


# 题目12：某个数字 n 的阶乘是通过将 1 到 n 之间的所有数字相乘得到的。
# 例如，数字 7 的阶乘是： 7×6×5×4×3×2×1 = 5040。
factorial = 1
for n in range(1, 11):
    factorial *= n
print(factorial)


# 题目1：定义一个函数 定义一个名为 greet 的函数，
# 它接受一个名字作为参数，并打印出 "Hello, [name]!"，
# 其中 [name] 是传入的名字。
def greet(name):
    print(f"Hello, [{name}]!")
    return

greet("Hlw")
greet("Lxq")

# 题目2：计算圆的面积 定义一个名为 circle_area 的函数，
# 它接受圆的半径作为参数，并返回该圆的面积。
import math
def circle_area(r):
    return math.pi * r ** 2

print(circle_area(5))

# 题目3：最大数 定义一个名为 max_number 的函数，
# 它接受三个数字作为参数，并返回这三个数字中的最大值。
def max_number(x, y, z):
    if x >= y and x >= z:
        return x
    elif y >= x and y >= z:
        return y
    else:
        return z

print(max_number(3, 7, 5))

# 题目4：斐波那契数列 定义一个名为 fibonacci 的函数，
# 它接受一个整数 n 作为参数，并返回斐波那契数列中的第 n 个数字。
# 斐波那契数列是这样一个序列：0, 1, 1, 2, 3, 5, 8, 13, ...，
# 其中每个数字是前两个数字的和。
def fibonacci(n):
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    else:
        return fibonacci(n - 1) + fibonacci(n - 2)
    
print(fibonacci(8))
        


# 题目5：字符串反转 定义一个名为 reverse_string 的函数，
# 它接受一个字符串作为参数，并返回该字符串的反转形式。
def reverse_string(string):
    return string[::-1]

print(reverse_string('Hello!'))


# 题目6：列表中的偶数 定义一个名为 find_evens 的函数，
# 它接受一个整数列表作为参数，并返回一个包含所有偶数的新列表。
def find_evens(list):
    return [n for n in list if n % 2 == 0]

print(find_evens([5,7,9,1,2,6,4,10]))

# 题目7：质数检查 定义一个名为 is_prime 的函数，
# 它接受一个整数作为参数，并返回一个布尔值，指示该整数是否为质数。
# 质数是只能被1和自身整除的大于1的整数。
def is_prime(n):
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, n + 1, 2):
        if n % i == 0:
            return False
        return True
    
print(is_prime(10))
print(is_prime(11))