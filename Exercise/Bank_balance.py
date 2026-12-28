
balance= 0
kyc = {}

def check_balance():
    print(f"Your current balance is {balance}")

def deposit(amount):
    global balance
    if amount > 0:
        balance += amount
    else:
        print("cannot deposit a negative or zero amount")

def withdraw(amount):
    global balance
    if amount < 0:
        print("Cannot withdraw a negative or zero")
        
    elif amount > balance:
        print("Insufficient balance ")
    
    else:
        balance -= amount

def update_kyc(docs):
    global kyc_documents
    kyc_documents.update(docs)

def check_kyc():
    if len(kyc_documents) == 0:
        print("KYC not done")
    else:
        for doc in kyc_documents:
            print(f"{doc}: {kyc_documents[doc]}")


if __name__ == "__main__":

    print("Welcome to AQZ Bank")
    while True:
        print("1. check your balance")
        print("2. Deposit an amount ")
        print("3. Withdraw an amount")
        print("4. Check kyc")
        print("5. Update kyc")
        print("6. Quit")

        choice=input("Enter your Choice: ")

        if choice == '1':
            check_balance()
            break
        elif choice == '2':
            amt = int(input("Enter money to deposite: "))
            deposit(amt)
            break
        elif choice == '3':
            amt = int(input("Enter money to withdraw: "))
            withdraw(amt)
            break
        elif choice == '4':
            check_kyc()
        elif choice == '5':
            kyc_docs ={}
            n_documents = int(input("Enter the number of deocuments you want to add: "))
            for i in range(n_documents):
                key = input("Enter the document type: ")
                value = input("Enter the document number: ")
                kyc_docs[key] = value
            update_kyc(kyc_docs)
            print("kyc updated ")
            break
        elif choice == '4':
            break
        else:
            print("Invalid input!!")

    print("Thank you for banking with us")




