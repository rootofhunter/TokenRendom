import asyncio
import os
import random
import string
import aiohttp
import json
from datetime import datetime, timedelta
from typing import Set, List, Dict
from dataclasses import dataclass
from threading import Lock

# Color codes for terminal UI
GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"
BG_CYAN = "\033[46;30m"
BG_GREEN = "\033[42;30m"
BG_RED = "\033[41;30m"
BG_YELLOW = "\033[43;30m"

# Configuration
OUTPUT_FILE = "tokens.txt"
VALID_TOKENS_FILE = "valid_tokens.txt"
ALLOWED_CHARS = string.ascii_letters + string.digits + "-_"
CONCURRENCY = 25
REQUEST_TIMEOUT = 8

@dataclass
class DashboardStats:
 total_checked: int = 0
 valid_tokens: int = 0
 last_update: datetime = datetime.now()
 history: List[Dict[str, str]] = None
 
 def __post_init__(self):
 if self.history is None:
 self.history = []

BANNER = f"""
{CYAN}{BOLD}╔═══════════════════════════════════════════════════════════════╗{RESET}
{CYAN}{BOLD}║{RESET} {MAGENTA}{BOLD}★ ROOT OF HUNTER ★{RESET} {CYAN}{BOLD}║{RESET}
{CYAN}{BOLD}║{RESET} {YELLOW}Token Generator v5.2{RESET} {CYAN}{BOLD}║{RESET}
{CYAN}{BOLD}╚═══════════════════════════════════════════════════════════════╝{RESET}
"""

def generate_token() -> str:
 first_digit = random.choice(string.digits[1:])
 rest_digits = "".join(random.choices(string.digits, k=9))
 prefix = first_digit + rest_digits
 fixed_middle = ":AA"
 suffix = "".join(random.choices(ALLOWED_CHARS, k=35))
 return f"{prefix}{fixed_middle}{suffix}"

# Dashboard Management
stats_lock = Lock()
dashboard_stats = DashboardStats()

def update_dashboard_stats(is_valid: bool, username: str = ""):
 with stats_lock:
 dashboard_stats.total_checked += 1
 if is_valid:
 dashboard_stats.valid_tokens += 1
 # Log the hit
 dashboard_stats.history.append({
 "ts": datetime.now().strftime("%H:%M:%S"),
 "token": username, # Using username as the display key
 "status": "Valid"
 })
 # Keep history manageable
 if len(dashboard_stats.history) > 20:
 dashboard_stats.history.pop(0)

def render_dashboard():
 """Renders a beautiful 3D-style animated dashboard using ANSI codes."""
 # Add a blinking cursor effect logic could be added here, 
 # but for now we use a clean refresh.
 
 # Top Bar
 print(BOLD + BG_CYAN + " " * 50 + RESET)
 print(BOLD + BG_CYAN + f"ROOT OF HUNTER | LIVE TRACKER | {datetime.now().strftime('%H:%M:%S')}".ljust(50) + RESET)
 print(BOLD + BG_CYAN + " " * 50 + RESET)

 # Main Content Area
 print(f"{CYAN}┌───────────────────────────────────────────────────────────────┐{RESET}")
 print(f"{CYAN}│{RESET} {YELLOW}STATUS & ACTIVITY{RESET} {CYAN}│{RESET}")
 print(f"{CYAN}├───────────────────────────────────────────────────────────────┤{RESET}")
 
 # Stats Grid
 print(f"{CYAN}│{RESET} {BOLD}Total Checked: {GREEN}{dashboard_stats.total_checked}{RESET} {CYAN}│{RESET}")
 print(f"{CYAN}│{RESET} {BOLD}Valid Tokens: {GREEN}{dashboard_stats.valid_tokens}{RESET} {CYAN}│{RESET}")
 print(f"{CYAN}├───────────────────────────────────────────────────────────────┤{RESET}")
 
 # History Section
 print(f"{CYAN}│{RESET} {BOLD}Recent Activity (Last 10 Hits):{RESET} {CYAN}│{RESET}")
 print(f"{CYAN}│{RESET}")
 
 # Display history items
 recent = dashboard_stats.history[-10:]
 if not recent:
 print(f"{CYAN}│{RESET} {YELLOW}[NO RECENT CLONES DETECTED]{RESET} {CYAN}│{RESET}")
 else:
 for item in recent:
 # Color code the status
 status_color = GREEN if item['status'] == 'Valid' else RED
 print(f"{CYAN}│{RESET} [{CYAN}{item['ts']}{CYAN}] {status_color}✓ {item['token']} {CYAN}│{RESET}")
 
 print(f"{CYAN}└───────────────────────────────────────────────────────────────┘{RESET}")
 print(f"{CYAN}╔═══════════════════════════════════════════════════════════════╗{RESET}")
 print(f"{CYAN}║{RESET} Use 'cls' or 'clear' to reset terminal or run the script twice.{RESET}")
 print(f"{CYAN}╚═══════════════════════════════════════════════════════════════╝{RESET}")
 print(f"{CYAN}{'-' * 80}{RESET}\n")

async def check_live_token(
 session: aiohttp.ClientSession,
 semaphore: asyncio.Semaphore,
 token: str,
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
 update_dashboard_stats(True, username)
 except Exception:
 update_dashboard_stats(False)

async def run_live_generate(seen_tokens: Set[str]) -> None:
 semaphore = asyncio.Semaphore(CONCURRENCY)
 
 print(f"\n{CYAN}{BOLD}▶ Live cloning & dashboard update started... (Press Ctrl + C to stop){RESET}\n")
 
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
 asyncio.create_task(check_live_token(session, semaphore, tok))
 for tok in batch
 ]
 await asyncio.gather(*tasks)
 
 # Refresh dashboard after each batch
 render_dashboard()
 
 except asyncio.CancelledError:
 pass
 except KeyboardInterrupt:
 print(f"\n\n{YELLOW}{BOLD}■ Live generation stopped.{RESET}")
 print(f"{CYAN}All tokens saved to: {os.path.abspath(OUTPUT_FILE)}{RESET}")
 if os.path.exists(VALID_TOKENS_FILE):
 print(f"{GREEN}Valid tokens saved to: {os.path.abspath(VALID_TOKENS_FILE)}{RESET}")

def main() -> None:
 os.system("cls" if os.name == "nt" else "clear")
 print(BANNER)
 print(f"{BOLD}[1]{RESET} {CYAN}Auto Generate{RESET} (Generate & display custom amount of tokens)")
 print(f"{BOLD}[2]{RESET} {GREEN}Live Generate{RESET} (Continuous background check with Dashboard)")
 print(f"{BOLD}[3]{RESET} {MAGENTA}Ultra Live Clone{RESET} (High-speed batch checking with visual history)")

 choice = input(f"\n{YELLOW}Select method (1, 2, or 3): {RESET}").strip()
 seen_tokens = load_existing_tokens(OUTPUT_FILE)

 if choice == "1":
 run_auto_generate(seen_tokens)
 elif choice == "2":
 try:
 asyncio.run(run_live_generate(seen_tokens))
 except KeyboardInterrupt:
 print(f"\n\n{YELLOW}{BOLD}■ Live generation stopped.{RESET}")
 print(f"{CYAN}All tokens saved to: {os.path.abspath(OUTPUT_FILE)}{RESET}")
 elif choice == "3":
 try:
 asyncio.run(run_live_generate_ultra(seen_tokens))
 except KeyboardInterrupt:
 print(f"\n\n{YELLOW}{BOLD}■ Ultra Live generation stopped.{RESET}")
 print(f"{CYAN}All tokens saved to: {os.path.abspath(OUTPUT_FILE)}{RESET}")
 else:
 print(f"{RED}Invalid choice. Please select 1, 2, or 3.{RESET}")

if __name__ == "__main__":
 main()
