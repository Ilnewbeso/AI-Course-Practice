# 列表
# 基本格式：列表名=【元素1，元素2，元素3，...】
# 列表中的元素可以是任意类型：数字、字符串、列表、字典...
# 列表可以进行嵌套
list = [1,2,3,4,5,6,7,8,9,10]
list2 = [1,'a', 'b', [1,2,'c']]
list3 = [[['a','b','c'],2,3],[4,5,6],[7,8,9,10]]
print(list2[1])
print(list3[0][0][1])
print(list3[0][1])
print(list[-1]) # 打印列表最后一个元素

# 列表遍历
for i in list:
    print(i)
    




# 列表常见操作
# 增
list1 = [1,2,3,4,5]
print(list1)
list1.append(6)
print(list1)

# insert：再列表指定位置插入一个元素
list1.insert(2,'aabbcc')
print(list1)

# 改
list1[5] = 10
print(list1)

# 查
# 直接按照下表进行查询
print(list3[0])
print(list3[2][0])
print(list3[0][0][1])

# 查看列表长度
print(len(list))

# in:判断指定元素是否vu你在于列表之中
# 如果存在就返回true 不存在返回false
print([4,5,6] in list3)
print(10 in list3)

# 删
# del语句
nlist = ['aa','bb','cc','dd']
print(nlist)
del nlist[2]
print(nlist)

# remove语句
# 根据元素的值来进行删除，列表中不存在该元素是会报错
# 列表中存在多个相同值只会删除第一个
nlist = ['aa','bb','cc','dd']
nlist.remove('dd')
print(nlist)

# 用for循环实现与remove语句相同功能
nlist = ['aa','bb','cc','dd']
for i in range(len(nlist)):
    if nlist[i-1] == 'cc':
        del nlist[i-1]
print(nlist)

# pop:删除指定下标的数据，默认删除最后一个元素
nlist = ['aa','bb','cc','dd']
nlist.pop()
print(nlist)
nlist.pop(0)
print(nlist)


# 栈：先进后出  &  队列：先进先出
# python的列表是一个栈(stack)


# e.g.在昵称列表中查询，输入的昵称是否存在在昵称列表中
# 如果存在，返回“注册失败，昵称已存在，请重新输入”
# 如果不存在，返回“注册成功，请登录”

niicklist = ['hlw', 'lxq', 'lwd', 'jjy', 'yhx', 'sht', 'zsc', 'wrb', 'zjh']
# while True:
#     nickname = input("Please input your nickname:")
#     if nickname in niicklist:
#         print("注册失败，昵称已存在，请重新输入")
#     else:
#         print("注册成功，请登录")
#         break
    
# index:返回指定数据所在位置的下标，如果查找的数据不存在：报错
print(niicklist.index('hlw'))

# count:返回指定数据在列表中出现的次数
print(niicklist.count('zzh'))


# 列表排序
# sort：将列表按照指定顺序重新排序，默认从小到大
lis = [8,1,4,5,7,3,9,2,10,6,11]
lis.sort() # 从小到大
print(lis)
lis.sort(reverse=True) #从大到小
print(lis)

# reverse:倒序，将列表倒置
lis = [8,1,4,5,7,3,9,2,10,6,11]
lis.reverse()
print(lis)


# 列表推导式
# 格式1：[表达式 for 变量 in 列表]
# PS:in后面不仅可以放列表还可以放range()

# 例子2：将数字1-5写入列表之中
li = []
for i in range(1,6):
    li.append(i)
print(li)

li = [i for i in range(1, 6)]
print(li)


# 格式2：[表达式 for 变量 in 列表 if 条件]
# if条件是可选的，如果if条件存在，只有满足条件的元素才可以添加到列表之中

# 例子3：将数字1-10写入列表之中，只添加奇数
li = [i for i in range(1,11) if (i%2 == 1)]
print(li)

li = []
for i in range(1,11):
    if i % 2 == 1:
        li.append(i)
print(li)

# 集合 Set ：无序的不重复的元素序列
my_set = {1,2,3,4,5,6,7,8,9,10,9,8,7,6,5,4,3,2,1,0}
# 集合元素唯一性
print(my_set)

my_set = set()
print(type(my_set))

# 集合常见操作
# 添加
my_set = {0,1,2,3,4,5,6,7,8,9,10}
my_set.add(12)
print(my_set)
my_set.add(3)
print(my_set)

# 删除
my_set = {0,1,2,3,4,5,6,7,8,9,10}
my_set.remove(6)
print(my_set)
my_set.discard(0)
print(my_set)
my_set.pop() #不用传参
print(my_set)

# 交集
set1 = {1,3,4,7,5,9}
set2 = {8,7,2,6,10,0}
print(set1 & set2)

# 并集
print(set1 | set2)





# 元组 Tuple：不可变的序列，元组中的元素不能被修改，元组用小括号来定义

Tua = (1,2,3,4,5,7,9,10,8)
print(Tua)

# 如果元组中只有一个元素，那么需要在元组后加逗号，否则该定义将不再是元组
tua1 = (1,)
tua2 = (1)
print(type(tua1))
print(type(tua2))

tua3 = (1,2,3,'hlw', 'lwd', 'yhx') #元组中的元素类型可任意
print(tua3)

# 空元组
tua4 = ()
print(tua4)
print(type(tua4))

# 元组与列表的区别
# 1.元组不可变，列表可变
# 2.元组用()定义，列表用[]定义


# 元组常见操作
# 查找
my_tuple = (1,0,2,4,9,3,6,7,8,10,0,1,5,3,0,7,9,10)
print(my_tuple.count(0)) # 统计元组中某个元素出现的次数
print(my_tuple.index(3)) # 查找元组中某个元素的下标
print(my_tuple[4:10]) #获取元组中某个区间的元素
print(len(my_tuple)) #获取元组中元素的个数或元组的长度









# 字典 dictionary ：无序的，键是唯一的，键值对
dic = {"name":"hlw", "age":18}

# 字典增删改查
# 查
# 通过键获取值
print(dic["name"])

# get方法获取值
print(dic.get("name"))

# 增
# 1.直接添加
dic["address"] = "Europe"
print(dic)

# update方法添加
dic.update({"location":"Spain","gender":"female"})
print(dic)

# 改
# 1.直接修改
dic["address"] = "Lebanon"
print(dic)

# 2.update方法修改
dic.update({"age":19})
print(dic)

# 删
# 1.del删除
del dic["age"]
print(dic)

# 2.pop删除
dic.pop("gender")
print(dic)

# 3.clear清空
dic.clear()
print(dic)


# 字典高级操作
dic = {'name': 'hlw', 'age': 18, 'address': 'Europe', 'location': 'Spain', 'gender': 'female'}
# 1.len获取字典中键值对个数
print(len(dic))

# 2.keys获取字典中所有键
print(dic.keys())
print(type(dic.keys()))

# 3.values获取字典中所有值
print(dic.values())
print(type(dic.values()))

# 4.items获取字典中所有键值对的内容
print(dic.items())
print(type(dic.items()))






# 函数
# 如果没有return或者return后没有表达式，函数返回None
# 如果return后跟一个值，函数直接返回该值给调用者
# return后跟多个值，以元组形式返回给调用者
def example1():
    pass # pass是占位符，表示什么都不做，返回None

def example2():
    return "你好"

def example3():
    return 1,"hello"

print(example1())
print(example2())
print(example3())

# 调用函数时输入的实参应该与形参一一对应


def example4(name = "zzh"):
    print(f"你好，{name}")

example4()
example4("hlw")

def example5(name,age):
    print(f"Bonjour, je m'applle {name}, je suis {age} ans")

example5("hlw",19)   
example5(age="hlw", name=18)

def example6(**kwargs):
    print(kwargs)
example6(age = 18, name = "zzh")

def example7(*args, **kwargs):
    print(args)
    print(kwargs)
example7(1,2,3,4,5,age = 18, name = "zzh")
# 绑定量和未绑定量


# 嵌套函数
def outer_function():
    def inner_function():
        print("This is an inner function")
    inner_function() #局部函数，只能被局部调用 局部函数可以调用其他的全局函数
outer_function() # 全局函数 全局函数可以互相调用
# 函数只能调用同级或者下一级别的函数，不可调用下下级别的函数