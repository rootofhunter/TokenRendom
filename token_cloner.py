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
    user_input = input(f"\n{YELLOW}Enter number of tokens to generate: {RESET}").strip()
    try:
        count = int(user_input)
        if count <= 0:
            print(f"{RED}Please enter a number greater than 0.{RESET}")
            return
    except ValueError:
        print(f"{RED}Invalid input. Please enter a valid number.{RESET}")
        return

    new_tokens = []
    while len(new_tokens) < count:
        candidate = generate_token()
        if candidate not in seen_tokens:
            seen_tokens.add(candidate)
            new_tokens.append(candidate)

    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        f.writelines(f"{t}\n" for t in new_tokens)

    print(f"\n{CYAN}{BOLD}── Generated Tokens ({len(new_tokens)}) ──{RESET}\n")
    for idx, tok in enumerate(new_tokens, start=1):
        print(f"[{idx}] {tok}")

    print(f"\n{GREEN}Successfully saved {len(new_tokens)} tokens to: {os.path.abspath(OUTPUT_FILE)}{RESET}")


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

        if is_valid:
            stats["valid"] += 1
            info = f" (@{username})" if username else ""
            print(f"{token}  {GREEN}{BOLD}SUCCESSFULLY{RESET}{GREEN}{info}{RESET}")
            with open(VALID_TOKENS_FILE, "a", encoding="utf-8") as vf:
                vf.write(token + "\n")


async def run_live_generate(seen_tokens: set[str]) -> None:
    semaphore = asyncio.Semaphore(CONCURRENCY)
    output_lock = asyncio.Lock()
    stats = {"checked": 0, "valid": 0}

    print(f"\n{CYAN}{BOLD}▶ Live cloning & API checking started... (Press Ctrl + C to stop){RESET}\n")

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
    print(f"{BOLD}[1]{RESET} {CYAN}Auto Generate{RESET}  (Generate & display custom amount of tokens)")
    print(f"{BOLD}[2]{RESET} {GREEN}Live Generate{RESET}  (Continuous background check, shows only valid hits)")

    choice = input(f"\n{YELLOW}Select method (1 or 2): {RESET}").strip()
    seen_tokens = load_existing_tokens(OUTPUT_FILE)

    if choice == "1":
        run_auto_generate(seen_tokens)
    elif choice == "2":
        try:
            asyncio.run(run_live_generate(seen_tokens))
        except KeyboardInterrupt:
            print(f"\n\n{YELLOW}{BOLD}■ Live generation stopped.{RESET}")
            print(f"{CYAN}All tokens saved to: {os.path.abspath(OUTPUT_FILE)}{RESET}")
            if os.path.exists(VALID_TOKENS_FILE):
                print(f"{GREEN}Valid tokens saved to: {os.path.abspath(VALID_TOKENS_FILE)}{RESET}")
    else:
        print(f"{RED}Invalid choice. Please select 1 or 2.{RESET}")


if __name__ == "__main__":
    main()
