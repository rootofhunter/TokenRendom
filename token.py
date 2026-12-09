cat << 'EOF' > /data/data/com.termux/files/home/TokenRendom/token.py
import random
import string


def random_digits(length):
    return "".join(random.choices(string.digits, k=length))


def random_secret(length):
    # এখানে TEST_ যুক্ত করেছি এবং তারপর র‍্যান্ডম ক্যারেক্টার দিচ্ছি
    return "TEST_" + "".join(
        random.choices(string.ascii_letters + string.digits + "_-", k=length)
    )


def generate_token():
    bot_id = random_digits(10)
    secret = random_secret(33)  # এখানে 33 ক্যারেক্টার দিচ্ছি
    return f"{bot_id}:{secret}"


def main():
    print("=" * 50)
    print(" RANDOM TOKEN GENERATOR (TEST PREFIX)")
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

        with open("tokens_test.txt", "w") as file:
            file.write("\n".join(tokens))

        print("\nSaved successfully: tokens_test.txt")

    except ValueError:
        print("Please enter a valid number.")


if __name__ == "__main__":
    main()
EOF
