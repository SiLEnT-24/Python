"""
create a simple number gussing game
the user gets 10 chances to guess a number
If the user gusses the number before 10 chances, stop asking the number from the user,say congrates and end the game
If user never gusses the number, ask them 10 times and then end the game

"""
import random

num = 1

print("Welcome to the number guessing game! You have 10 attempts.")
print("The secret number is between 1 and 50")
secret_number = random.randint(1, 50)
attempts = 10
is_guessed = False

while num <= 10:
    print(f"you have {attempts} attempts left.")
    user_input = int(input("Enter your guess: "))
    if user_input == secret_number:
        print("Congratulations! You guessed the number correctly.")
        is_guessed = True
        break
    else:
        if user_input < secret_number:
            higher_or_lower = "higher"
        else:
            higher_or_lower = "lower"
        print(f"your guess is wrong, try again {higher_or_lower} number.")
    num+=1
    attempts-=1
if not is_guessed:
    print("bad luck! You have used all your attempts.")
print(f"The secret number was {secret_number}. Game Over!")