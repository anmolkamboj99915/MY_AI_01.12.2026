class BankAccount:
    def __init__(self, balance):
        self.balance = balance

    def deposit(self, amount):
        self.balance = self.balance + amount

    def withdraw(self, amount):
        if amount > self.balance:
            print("Insufficient funds")
        else:
            self.balance = self.balance - amount

    def transfer(self, target, amount):
        self.withdraw(amount)
        target.deposit(amount)


def main():
    a = BankAccount(100)
    b = BankAccount(50)

    a.transfer(b, 200)

    print(a.balance)
    print(b.balance)


main()