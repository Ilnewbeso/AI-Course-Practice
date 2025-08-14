a = input("input a:")
b = input("input b:")

# 方法一：使用字符串拼接
print("a is " + a + ", b is " + b)

# 方法2：使用format方法（推荐）
print("a is {}, b is {}". format(a, b))

# 方法3：使用f-string1
print(f"a is {a}, b is {b}")


# lower()方法将字符串转为小写
text = "Master of Manifestation"
lowercase_text = text.lower()
print(lowercase_text)

# upper将字符串转换为大写
text = "Master of Manifestation"
uppercase_text = text.upper()
print(uppercase_text)

# strip删除字符串中的空格
text = " Master of Manifestation "
stripprd_text = text.strip()
print(stripprd_text)



# while循环
# 1-100的累加
sum = 0
i = 1
while i <= 100:
    sum += i
    i += 1
print(sum)

# 九九乘法表
i = 1 # 行
while i <= 9:
    j = 1 # 列
    while j <= i:
        print(f"{j}*{i}={j*i}", end='\t')
        j += 1 # 摆脱内循环的条件
    i += 1 # 摆脱外循环的条件
    print() # 换行
    

# for循环 迭代循环
# 例子: 1-100累加
sum = 0
for i in range(1, 101): # range[1,101]表示1-100的数,range函数包前不包后
    sum += i
print(sum)

# 99乘法表
for i in range(1, 10):
    for j in range(1, i+1):
        print(f"{j}*{i}={j*i}", end='\t')
    print()
    
    
# break continue 关键字
# break跳出整个循环 continue 跳出当前循环，进入下一个循环




# 字符串运算符
str1 = "金钱源源不断向我涌来"
str2 = "我就是金钱磁铁"
print(str1 + str2)
print(str1 * 2)
print(str2[0])
print(str1[-1]) # 索引
print(str1[-2])
print(str1[9])
print(str1[2 : 5]) # 截取
print("爱" in str2) # 检测字符是否在字符串中
print("我" not in str1)
print(r"我爱你\n对不起\n谢谢你\n请原谅") # 将‘\n’修正成特定字符而非换行符
print(R"我爱你\n对不起\n谢谢你\n请原谅")
print("我爱你\n对不起\n谢谢你\n请原谅")





# 字符串常见操作
# find查找子字符串在字符串中第一次出现的位置，没有则返回-1
# 格式： find(子字符串，开始位置，结束位置)
str = "我一直永远永永远远爱你"
print(str.find('我'))
print(str.find('一'))

# index：查找子字符串在字符串中第一次出现的位置，没有则抛出异常
print(str.index('爱'))
# print(str.index('一'))

# count查找子字符串在字符串中出现的次数
# 格式：count(子字符串，开始位置，结束位置)，默认全部查找
print(str.count('永'))
print(str.count('永', 2, 4))
print(str.count('一', 0, 4))

# replace替代字符串中指定的子字符串为指定子字符串
# replace(就子字符串，新子字符串，替换次数) 默认全部替换
print(str.replace("永远", "一直", 1))
print(str.replace("永远", "一直"))

# 大小写转换
str_1 = "I Love You"
print(str_1.upper())
print(str_1.lower())
# 首字母大写
str_2 = "i Love You"
print(str_2.capitalize())

# split分割字符串
# 格式：split(str, num) num表示分割次数
str3 = "I,Love,U,So,Much"
print(str3.split(','))
print(str3.split(','), 3)

# startwith：字符串是否以特定字符串开头
# endwith：字符串是否以指定字符串结尾
print(str_1.startswith("I", 0, 10))
print(str_1.endswith("ou", 0, 10))

# 判断是否全部为大/小写
print(str_1.isupper())
print(str_1.islower())