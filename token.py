
import random
import string

def random_digits(length):
    return ''.join(random.choices(string.digits, k=length))

def random_secret(length):
    chars = string.ascii_letters + string.digits + "_-"
    return ''.join(random.choices(chars, k=length))

def generate_token():
    bot_id = random_digits(10)
    secret = random_secret(35)
    return f"{bot_id}:TEST_{secret}"

def main():
    print("=" * 45)
    print("       RANDOM TOKEN GENERATOR")
    print("=" * 45)

    try:
        amount = int(input("\nHow many tokens? "))

        if amount < 1 or amount > 10000:
            print("Enter a number between 1 and 10000.")
            return

        tokens = [generate_token() for _ in range(amount)]

        print("\nGenerated Dummy Tokens:\n")

        for i, token in enumerate(tokens, 1):
            print(f"{i}. {token}")

        with open("tokens.txt", "w") as file:
            file.write("\n".join(tokens))

        print("\nSaved successfully: tokens.txt")

    except ValueError:
        print("Please enter a valid number.")

if __name__ == "__main__":
    main()
