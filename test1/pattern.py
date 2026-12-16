# Write a program to print given pattern
number = 1
for row in range(1, 4):
	for j in range(row):
		print(number, end=" ")
		number += 1
	print()