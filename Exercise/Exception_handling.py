try:
    with open("E:/Python/Exercise/practice1.text",'rt') as fh:
        data = fh.read()
except FileNotFoundError as file_er:
    print("File that you are trying to open does not exist")
    print(file_er)
else:
    print(data)