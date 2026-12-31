text = input("Enter text to write the file: ")

fh = open("output.txt",'wt')
fh.write(text + "\n")
fh.close()
print("Data successfully written to output.text.")

text = input("Enter additional text to append: ")

fh = open("output.txt",'at')
fh.write(text + "\n")
fh.close()

print("Data successfully appended.")