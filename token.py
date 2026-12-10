import random
import string


def generate_token():
    # প্রথম অংশ: ১০ ডিজিটের র‍্যান্ডম সংখ্যা (প্রথম ডিজিট 1-9 এর মধ্যে রাখা হয়েছে যাতে 0 দিয়ে শুরু না হয়)
    first_digit = random.choice(string.digits[1:])
    rest_digits = "".join(random.choices(string.digits, k=9))
    prefix = first_digit + rest_digits

    # ফিক্সড অংশ
    fixed_middle = ":AA"

    # শেষ অংশ: স্যাম্পলগুলোর মতো বড় হাতের অক্ষর, ছোট হাতের অক্ষর, সংখ্যা, '-' এবং '_' (মোট ৩৫ ক্যারেক্টার)
    allowed_chars = string.ascii_letters + string.digits + "-_"
    suffix = "".join(random.choices(allowed_chars, k=35))

    return f"{prefix}{fixed_middle}{suffix}"


def main():
    try:
        count = int(input("কয়টি টোকেন জেনারেট করতে চান? "))
        if count <= 0:
            print("দয়া করে ১ বা তার বেশি সংখ্যা দিন।")
            return
    except ValueError:
        print("সঠিক সংখ্যা লিখুন।")
        return

    tokens = [generate_token() for _ in range(count)]

    print("\n--- জেনারেট হওয়া টোকেন ---")
    for t in tokens:
        print(t)

    save = input("\nটোকেনগুলো কি ফাইলে (generated_tokens.txt) সেভ করতে চান? (y/n): ").strip().lower()
    if save == "y":
        with open("generated_tokens.txt", "w", encoding="utf-8") as f:
            for t in tokens:
                f.write(t + "\n")
        print("ফাইলটি generated_tokens.txt নামে সেভ করা হয়েছে।")


if __name__ == "__main__":
    main()
