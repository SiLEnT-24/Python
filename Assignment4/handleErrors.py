try:
    fh = open("sample.txt", 'wt')
    fh.write("This is a sample text file.\n")
    fh.write("It contains multiple lines")
    fh.close()

    fh = open("sample.txt",'rt')
    content = fh.read()
    print(content)

    fh.close()

except FileNotFoundError:
    print("The file sample.txt was not found.")