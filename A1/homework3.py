# 1、定义一个名为BankAccount的类。 
# 2、类中应该包含至少两个属性：account_holder（账户持有者）和balance（余额），初始余额可以设置为0。 
# 3、类中应该包含方法：deposit(amount)（存款），withdraw(amount)（取款），以及get_balance()（查看余额）。 
# 4、确保取款操作不会使账户余额变为负数。如果取款金额大于当前余额，打印一条消息指出余额不足。 
# 5、创建一个名为SavingsAccount的类，该类继承自BankAccount类。 
# 6、为SavingsAccount添加一个名为interest_rate的属性，以及一个方法apply_interest()，
# 该方法用于根据当前余额和年利率计算并添加利息到账户余额中。
# apply_interest接受两个参数，一个是存款年限，一个是利率。

class BankAccount:
    def __init__(self, account_holder, initial_balance=0):
        self.account_holder = account_holder # 将传入的参数绑定到实例变量 以便后续方法使用
        self.balance = initial_balance
    def deposit(self, amount):
        if amount > 0:
            self.balance += amount # 增加账户余额
            print(f'Successfully deposited {amount} euro.')
            print(f'Current balance is {self.balance} euro.')
        else:
            print('Deposit amount must be greater than 0')
    def withdraw(self, amount):
        if amount > 0:
            if amount <= self.balance:
                self.balance -= amount
                print(f'Successfully withdrawed {amount} euro')
                print(f'Current balance is {self.balance} euro.')
            else:
                print("Insufficient balance, withdrawal failed")
        else:
            print("Withdrawal amount must be greater than 0")
    def getbalance(self):
        return self.balance
    def __str__(self):
        return f'Account Holder: {self.account_holder}, Current Balance: {self.balance}'

class SavingsAccount(BankAccount):
    def __init__(self, account_holder, initial_balance=0, interest_rate=0.03):
        super().__init__(account_holder, initial_balance) #继承父类的所有功能和参数
        self.interest_rate = interest_rate
    def apply_interest(self, years, rate=None):
        if rate is None:
            rate = self.interest_rate
        if years <= 0:
            print('Number of years must be greater than 0')
        if rate <= 0:
            print('Interest rate must be greater than 0')
            return
        interest = self.balance * (1 + rate) ** years - self.balance
        self.balance += interest
        print(f"Applied interest for {years} years at {rate*100:.2f}%, earned {interest:.2f}.")
        print(f"Current balance: {self.balance:.2f}")
    def __str__(self):
        return (f"Account Holder: {self.account_holder}, Current Balance: {self.balance}, Annual Interest Rate: {self.interest_rate*100:.2f}%")
    
# 创建 BankAccount 实例
account = BankAccount("hlw")
account.deposit(1000)  # 成功存款 1000 元。当前余额为 1000 元。
account.withdraw(500)  # 成功取款 500 元。当前余额为 500 元。
account.withdraw(600)  # 余额不足。当前余额为 500 元，无法取款 600 元。

# 创建 SavingsAccount 实例
savings_account = SavingsAccount("hlw", 2000)
savings_account.apply_interest(5)  # 应用利率 3.0% 5 年后，获得利息 159.27 元。当前余额为 1159.27 元。
savings_account.apply_interest(3, 0.05)  # 应用利率 5.0% 3 年后，获得利息 193.44 元。当前余额为 1352.71 元。