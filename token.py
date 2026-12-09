import random
import string
import os

def random_digits(length):
 return ''.join(random.choices(string.digits, k=length))

def random_secret(length):
 # টোকেনের শুরুতে AA যোগ করা
 return 'AA' + ''.join(random.choices(string.ascii_letters + string.digits + "_-", k=length))

def generate_token():
 bot_id = random_digits(10)
 secret = random_secret(33) # এখানে 33 ক্যারেক্টার দিচ্ছি
 return f"{bot_id}:{secret}"

def main():
 print("=" * 50)
 print(" RANDOM TOKEN GENERATOR (AA PREFIX)")
 print("=" * 50)

 try:
 amount = int(input("\nHow many tokens? "))

 if amount < 1 or amount > 10000:
 print("Enter a number between 1 and 10000.")
 return

 tokens = [generate_token() for _ in range(amount)]

 print("\nGenerated Tokens:\n")

 for i, token in enumerate(tokens, 1):
 print(f"{i}. {token}")

 with open("tokens_aa.txt", "w") as file:
 file.write("\n".join(tokens))

 print(f"\nSaved successfully: tokens_aa.txt")

 except ValueError:
 print("Please enter a valid number.")

if __name__ == "__main__":
 main()
