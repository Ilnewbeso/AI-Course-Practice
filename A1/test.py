def decorator1(func):
    def wrapper():
        print("Decorator 1 before function call.")
        func()
        print("Decorator 1 after function call.")
    return wrapper

def decorator2(func):
    def wrapper():
        print("Decorator 2 before function call.")
        func()
        print("Decorator 2 after function call.")
    return wrapper

@decorator1
@decorator2
def say_hello():
    print("Hello!")

say_hello()