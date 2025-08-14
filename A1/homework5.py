# 练习题 1: 读取文件内容 编写一个Python程序来打开一个名为example.txt的文件，
# 并读取其内容。然后，打印文件的内容到控制台。
try:
    with open('example.txt', 'r', encoding = 'utf-8') as file:
        content = file.read()
        print(content)
except FileNotFoundError:
    print('Error: Could not find the file')
except Exception as e:
    print(f"Wrong:{str(e)}")
    
# 练习题 2: 写入文件 编写一个Python程序来创建一个名为output.txt的文件，
# 并写入以下内容：“Hello, World!”。如果文件已存在，请覆盖旧内容。
try:
    with open('output.txt', 'w', encoding = 'utf-8') as file:
        file.write('Hello, World!')
    with open('output.txt', 'r', encoding = 'utf-8') as file:
        content = file.read()
        print(content)
except Exception as e:
    print('wrong!')
    
# 练习题 3: 逐行读取 编写一个Python程序来逐行读取example.txt文件的内容，
# 并将每行内容打印到控制台，行号也应该一并打印。
try:
    with open('example.txt', 'r', encoding = 'utf-8') as file:
        line_number = 1
        for line in file:
            print(f'{line_number}: {line.rstrip()}')
            line_number += 1
except FileNotFoundError:
    print('Error: Cannot find this file!')
except Exception as e:
    print(f'Wrong:str(e)')
    
# 练习题 4: 文件中追加内容 编写一个Python程序，向名为output.txt的文件追加内容。
# 追加的内容为：“Here is some additional text.”。确保不会覆盖现有内容。
try:
    with open("example.txt", 'a', encoding = 'utf-8') as file:
        file.write("Here is some addition text. \n")
    with open('example.txt', 'r', encoding = 'utf-8') as file:
        content = file.read()
        print(content)
except PermissionError:
    print("Error: The text had not been written into the file!")
except Exception as e:
    print(f"Adeed content has wrong: {str(e)}")
    
# 练习题 5: 统计文件中的单词数量 编写一个Python程序来计算example.txt文件中的单词数量，
# 并将结果打印到控制台。可以假设文件中的所有单词都是以空格分隔的。
def count_words_in_file(filename):
    try:
        with open(filename, 'r', encoding = 'utf-8') as file:
            content= file.read()
            words = content.split()
            word_count = len(words)
            print(f'The number of words in {filename} is {word_count} \n')
    except FileNotFoundError:
        print(f'Error: Cannot find {filename}!')
    except Exception as e:
        print(f'Wrong!{str(e)}')
    
count_words_in_file('output.txt')

# 练习题 6: 列表内容写入文件 假设有一个列表data = ['One', 'Two', 'Three']，
# 编写一个Python程序将此列表中的每个元素写入到名为list_output.txt的文件中，每个元素占一行。
data = ['Un', 'Duex', 'Trois', 'Quatre', 'Cinq']
try:
    with open("output.txt", 'w', encoding = 'utf-8') as file:
        for i in data:
            file.write(f'{i}\n')
    with open("output.txt", 'r', encoding = 'utf-8') as file:
        content = file.read()
        print(content)
except Exception as e:
    print(f"Error: {str(e)}")

# 练习题 7: 读取文件并排序内容 编写一个Python程序来读取example.txt文件的内容，
# 假设文件的每行都包含一个单词。然后，将这些单词按字典顺序排序，并将排序后的单词列表打印到控制台。
def read_sort_print(filename):
    try:
        with open(filename, 'r', encoding = 'utf-8') as file:
            words = [line.strip() for line in file.readlines()]
            sorted_words = sorted(words)
            print("The list after sorted:")
            for word in sorted_words:
                print(word)
            return sorted_words
    except FileNotFoundError:
        print("Could not find the file!")
    except Exception as e:
        print(f'Error: {str(e)}')
        
read_sort_print('example.txt')

# 练习题 8: 查找并替换文件中的文本 编写一个Python程序来读取example.txt文件的内容，
# 查找所有出现的“example”单词，并将其替换为“sample”。然后，将修改后的内容写回到同一个文件中。
def find_replace(filename, old_text, new_text):
    try:
        with open(filename, 'r',encoding = 'utf-8') as file:
            content = file.read()
            modified_content = content.replace(old_text, new_text)
            if modified_content == content:
                print(f"未找到 '{old_text}'，文件内容未更改")
                return False
            
        with open(filename, 'w', encoding = 'utf-8') as file:
            file.write(modified_content)
        print(f"Successfully replaced '{old_text}' to '{new_text}'")
        return True
    except FileNotFoundError:
        print('Could not find the file!')
    except Exception as e:
        print(f'Error: {str(e)}')

find_replace('output.txt', 'Hello', 'Love')