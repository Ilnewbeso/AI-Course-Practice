# 题目1：使用 datetime 模块 编写一个函数 print_current_date，
# 不接受任何参数，打印当前日期为 "Year-Month-Day" 的格式。
# 使用 datetime 模块来获取当前日期。
from datetime import datetime
def print_current_date():
    current_time = datetime.now().date()
    formatted_date = current_time.strftime("%Y-%m-%d")
    print(formatted_date)
    
print_current_date()

# 题目2：使用 math 模块 编写一个函数 calculate_sqrt，接受一个数字作为参数，
# 并返回其平方根。使用 math 模块中的 sqrt 函数来计算这个值。
import math
def calculate_sqrt(n):
    if n < 0:
        raise ValueError("输入不能为负数！")
    return math.sqrt(n)

print(calculate_sqrt(7))


# 题目3：使用 random 模块 编写一个函数 generate_random_numbers，
# 接受两个参数：n（要生成的随机数的数量）和 upper_limit（随机数的上限），
# 并返回一个包含 n 个小于 upper_limit 的随机整数的列表。使用 random 模块实现。
import random
def generate_random_numbers(n, upper_limit):
    return [random.randint(0, upper_limit - 1) for _ in range(n)]

print(generate_random_numbers(5, 10))


# 题目4：创建一个自定义模块，用于处理文本数据
# 任务要求：
# 创建一个名为text_handler的Python模块。
# 在text_handler模块中，至少定义以下四个函数：
# count_words(text): 接受一个字符串text作为参数，返回这个字符串中单词的总数。
# count_sentences(text): 接受一个字符串text作为参数，返回这个字符串中句子的总数。可以简单地以句号、问号和感叹号作为句子结束的标识。
# average_word_length(text): 接受一个字符串text作为参数，返回这个字符串中平均单词长度。可以通过总字符数除以单词数计算得出。 
# top_n_words(text, n): 接受一个字符串text和一个整数n作为参数，返回这个字符串中出现频率最高的n个单词及其频率。
# 创建一个名为main.py的Python文件，在这个文件中导入text_handler模块，
# 并使用导入的模块中的函数对任意给定的文本进行处理，最后打印处理结果。

import text_handler
def main():
    sample_text = """Hello World!"""

    print("分析的文本样本:")
    print(sample_text)

    word_count = text_handler.count_words(sample_text)
    print(f"文本中的单词总数: {word_count}")

    sentence_count = text_handler.count_sentences(sample_text)
    print(f"文本中的句子总数: {sentence_count}")

    avg_length = text_handler.average_word_length(sample_text)
    print(f"平均单词长度: {avg_length:.2f} 个字符")
    
    n = 10
    top_words = text_handler.top_n_words(sample_text, n)
    
    print(f"\n出现频率最高的 {n} 个单词:")
    print("排名  |  单词  |  出现次数")
    
    for i, (word, count) in enumerate(top_words, 1):
        print(f"{i:<5} |  {word:<6} |  {count}")
    
    # 测试自定义文本
    print("\n你想分析自己的文本吗？")
    choice = input("输入 'y' 进行自定义文本分析，或按任意键退出: ")
    
    if choice.lower() == 'y':
        custom_text = input("\n请输入你想分析的文本: ")
        
        print("\n自定义文本分析结果:")
        print(f"单词总数: {text_handler.count_words(custom_text)}")
        print(f"句子总数: {text_handler.count_sentences(custom_text)}")
        print(f"平均单词长度: {text_handler.average_word_length(custom_text):.2f} 个字符")
        
        n = 5  # 默认获取前5个高频词
        top_words = text_handler.top_n_words(custom_text, n)
        
        if top_words:
            print(f"\n出现频率最高的 {n} 个单词:")
            for i, (word, count) in enumerate(top_words, 1):
                print(f"{i}. {word}: {count}次")
        else:
            print("\n没有足够的文本来分析高频词。")

if __name__ == "__main__":
    main()