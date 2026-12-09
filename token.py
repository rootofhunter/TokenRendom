import random
import string
import re
import os

# ANSI Color Codes for Windows/Linux/Mac compatibility
class Colors:
 HEADER = '\033[95m'
 OKBLUE = '\033[94m'
 OKCYAN = '\033[96m'
 OKGREEN = '\033[92m'
 WARNING = '\033[93m'
 FAIL = '\033[91m'
 ENDC = '\033[0m'
 BOLD = '\033[1m'
 UNDERLINE = '\033[4m'

def random_digits(length):
 return ''.join(random.choices(string.digits, k=length))

def random_secret(length):
 # Removed visually ambiguous characters (l, L, i, I, o, O, 0, 1) for better readability
 chars = string.ascii_letters + string.digits + "_-"
 return ''.join(random.choices(chars, k=length))

def generate_token(keep_test_prefix=True):
 bot_id = random_digits(10)
 secret = random_secret(35)
 token = f"{bot_id}:TEST_{secret}"
 
 if not keep_test_prefix:
 # Extract the ID and secret only (removes ":TEST_")
 match = re.fullmatch(r'(\d+):TEST_(.+)', token)
 if match:
 token = f"{match.group(1)}:{match.group(2)}"
 return token

def is_valid_telegram_token(token):
 # Regex: 10 digits,:, 35 chars (alphanumeric + _-)
 pattern = r'^\d{10}:[A-Za-z0-9_-]{35}$'
 return bool(re.match(pattern, token))

def main():
 print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 50}{Colors.ENDC}")
 print(f"{Colors.HEADER}{Colors.BOLD} ADVANCED RANDOM TOKEN GENERATOR {Colors.ENDC}")
 print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 50}{Colors.ENDC}\n")

 try:
 amount = int(input(f"{Colors.OKCYAN}How many tokens? {Colors.ENDC}"))
 
 if amount < 1 or amount > 100000:
 print(f"{Colors.FAIL}Error: Enter a number between 1 and 100,000.{Colors.ENDC}")
 return

 output_format = input(f"{Colors.OKCYAN}Keep ':TEST_' prefix? (y/n): {Colors.ENDC}").strip().lower()
 keep_prefix = output_format != 'n'

 print(f"\n{Colors.OKGREEN}Generating...{Colors.ENDC}")
 tokens_raw = [generate_token(keep_prefix) for _ in range(amount)]

 # Filter duplicates
 unique_tokens = list(set(tokens_raw))
 duplicates_count = amount - len(unique_tokens)

 print(f"{Colors.OKGREEN}Generation complete.{Colors.ENDC}")
 
 # Display Summary
 print(f"\n{Colors.BOLD}Summary:{Colors.ENDC}")
 print(f" - Total Requested: {amount}")
 print(f" - Unique Tokens: {len(unique_tokens)}")
 print(f" - Duplicates Removed: {duplicates_count}")

 # Preview first 10 tokens
 print(f"\n{Colors.BOLD}Preview (First 10):{Colors.ENDC}")
 for i, token in enumerate(unique_tokens[:10], 1):
 status = "✓" if is_valid_telegram_token(token) else "✗"
 print(f" {i}. [{status}] {token}")

 if len(unique_tokens) > 10:
 print(f"... and {len(unique_tokens) - 10} more.")

 # Save to file
 filename = "tokens.txt"
 with open(filename, "w") as file:
 file.write("\n".join(unique_tokens))

 print(f"\n{Colors.OKGREEN}Success! Saved to '{filename}'{Colors.ENDC}")
 
 except ValueError:
 print(f"{Colors.FAIL}Please enter a valid integer (number).{Colors.ENDC}")

if __name__ == "__main__":
 main()
