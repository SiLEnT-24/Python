"""write a program to simulate a roll of a die/dice 
A die has 6 faces with numbers 1 to 6 written on them
The program advice should randomly print a number between 1 and 6 ."""

import random

print("Rolling the die...")

while True:
    choice = input("press `Enter` to roll the die or `q` to quit ")
    choice = choice.strip()
    if choice == 'q':
        print("Thank you for playing!")
        break
    elif choice == '':
        number = random.randint(1, 6)
        print(f"You rolled a {number}")
    else:
        print("Invalid input")
        
print("Game Over")
