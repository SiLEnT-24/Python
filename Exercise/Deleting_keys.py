"""
We have the following dictionary containing details:

user = {
    "name": "John Doe",
    "age": 30,
    "email": "john.doe@example.com",
    "address": "123 Main St, Anytown, USA",
    "country": "USA"
}

List of sensitive information to delete
sensitive_info = ["password", "address"]

"""
user = {
    "name": "John Doe",
    "age": 30,
    "email": "john.doe@example.com",
    "address": "123 Main St, Anytown, USA",
    "country": "USA"
}

sensitive_info = ["password", "address", "phone"]

# for key in sensitive_info:
#     print(f"key: {key}, value: {user[key]}")
#     user.pop(key)

# print(user)
for key in sensitive_info:
    if key in user:
        print(f"Deleted => key: {key}, value: {user[key]}")
        user.pop(key)
    
    else:
        print(f"Key: {key} not found in user dictionary")


print(user)