import asyncio
import os
import random
import string
import aiohttp

OUTPUT_FILE = "tokens.txt"
VALID_TOKENS_FILE = "valid_tokens.txt"
ALLOWED_CHARS = string.ascii_letters + string.digits + "-_"
CONCURRENCY = 25
REQUEST_TIMEOUT = 8

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

BANNER = f"""
{CYAN}{BOLD}╔══════════════════════════════════════╗{RESET}
{CYAN}{BOLD}║{RESET}       {MAGENTA}{BOLD}★  ROOT OF HUNTER  ★{RESET}         {CYAN}{BOLD}║{RESET}
{CYAN}{BOLD}║{RESET}        {YELLOW}Token Generator{RESET}               {CYAN}{BOLD}║{RESET}
{CYAN}{BOLD}╚══════════════════════════════════════╝{RESET}
"""


def generate_token() -> str:
    first_digit = random.choice(string.digits[1:])
    rest_digits = "".join(random.choices(string.digits, k=9))
    prefix = first_digit + rest_digits

    fixed_middle = ":AA"
    suffix = "".join(random.choices(ALLOWED_CHARS, k=35))

    return f"{prefix}{fixed_middle}{suffix}"


def load_existing_tokens(filepath: str) -> set[str]:
    existing = set()
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                token = line.strip()
                if token:
                    existing.add(token)
    return existing


def run_auto_generate(seen_tokens: set[str]) -> None:
    user_input = input(f"\n{YELLOW}কয়টি টোকেন বানাতে চান? সংখ্যা লিখুন: {RESET}").strip()
    try:
        count = int(user_input)
        if count <= 0:
            print(f"{RED}দয়া করে ১ বা তার বেশি সংখ্যা দিন।{RESET}")
            return
    except ValueError:
        print(f"{RED}সঠিক সংখ্যা লিখুন।{RESET}")
        return

    new_tokens = []
    while len(new_tokens) < count:
        candidate = generate_token()
        if candidate not in seen_tokens:
            seen_tokens.add(candidate)
            new_tokens.append(candidate)

    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        f.writelines(f"{t}\n" for t in new_tokens)

    print(f"\n{CYAN}{BOLD}── জেনারেট হওয়া টোকেনসমূহ ({len(new_tokens)}টি) ──{RESET}\n")
    for idx, tok in enumerate(new_tokens, start=1):
        print(f"[{idx}] {tok}")

    print(f"\n{GREEN}সফলভাবে {len(new_tokens)}টি টোকেন সেভ হয়েছে: {os.path.abspath(OUTPUT_FILE)}{RESET}")


async def check_live_token(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    token: str,
    output_lock: asyncio.Lock,
    stats: dict,
) -> None:
    url = f"https://api.telegram.org/bot{token}/getMe"
    async with semaphore:
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)) as resp:
                data = await resp.json(content_type=None)
                is_valid = resp.status == 200 and isinstance(data, dict) and data.get("ok") is True
                username = ""
                if is_valid and isinstance(data.get("result"), dict):
                    username = data["result"].get("username", "")
        except Exception:
            is_valid = False
            username = ""

    async with output_lock:
        stats["checked"] += 1
        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(token + "\n")

        # শুধু যেগুলো ok: true আসবে সেগুলোই উপরে দেখাবে
        if is_valid:
            stats["valid"] += 1
            info = f" (@{username})" if username else ""
            print(f"{token}  {GREEN}{BOLD}সাকসেসফুলি{RESET}{GREEN}{info}{RESET}")
            with open(VALID_TOKENS_FILE, "a", encoding="utf-8") as vf:
                vf.write(token + "\n")


async def run_live_generate(seen_tokens: set[str]) -> None:
    semaphore = asyncio.Semaphore(CONCURRENCY)
    output_lock = asyncio.Lock()
    stats = {"checked": 0, "valid": 0}

    print(f"\n{CYAN}{BOLD}▶ লাইভ ক্লোনিং ও API চেক চলছে... (শুধু সফল টোকেন দেখাবে; থামাতে Ctrl + C চাপুন){RESET}\n")

    connector = aiohttp.TCPConnector(limit=CONCURRENCY)
    async with aiohttp.ClientSession(connector=connector) as session:
        try:
            while True:
                batch = []
                while len(batch) < CONCURRENCY:
                    candidate = generate_token()
                    if candidate not in seen_tokens:
                        seen_tokens.add(candidate)
                        batch.append(candidate)

                tasks = [
                    asyncio.create_task(check_live_token(session, semaphore, tok, output_lock, stats))
                    for tok in batch
                ]
                await asyncio.gather(*tasks)
        except asyncio.CancelledError:
            pass


def main() -> None:
    os.system("cls" if os.name == "nt" else "clear")
    print(BANNER)
    print(f"{BOLD}[1]{RESET} {CYAN}Auto Generate{RESET}  (ইনপুট অনুযায়ী টোকেন বানিয়ে শো করবে)")
    print(f"{BOLD}[2]{RESET} {GREEN}Live Generate{RESET}  (ভেতরে ক্লোন চলবে, শুধু OK আসলে সাকসেসফুলি দেখাবে)")

    choice = input(f"\n{YELLOW}মেথড সিলেক্ট করুন (1 অথবা 2): {RESET}").strip()
    seen_tokens = load_existing_tokens(OUTPUT_FILE)

    if choice == "1":
        run_auto_generate(seen_tokens)
    elif choice == "2":
        try:
            asyncio.run(run_live_generate(seen_tokens))
        except KeyboardInterrupt:
            print(f"\n\n{YELLOW}{BOLD}■ লাইভ জেনারেট বন্ধ করা হয়েছে।{RESET}")
            print(f"{CYAN}মোট চেক হয়েছে: {stats_count_info(OUTPUT_FILE)}{RESET}")
            if os.path.exists(VALID_TOKENS_FILE):
                print(f"{GREEN}সফল টোকেন ফাইল: {os.path.abspath(VALID_TOKENS_FILE)}{RESET}")
    else:
        print(f"{RED}সঠিক অপশন (1 বা 2) নির্বাচন করুন।{RESET}")


def stats_count_info(filepath: str) -> str:
    return os.path.abspath(filepath)


if __name__ == "__main__":
    main()
