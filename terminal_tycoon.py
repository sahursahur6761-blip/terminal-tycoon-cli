import json
import os
import sys
import cmd
import random
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional

# --- UI Constants & ASCII Art ---

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

ASCII_OFFICE = f"""{Colors.CYAN}
     _________________
    |  TYCOON TOWER   |
    |_________________|
    |  _   _   _   _  |
    | | | | | | | | | |
    | |_| |_| |_| |_| |
    |  _   _   _   _  |
    | | | | | | | | | |
    | |_| |_| |_| |_| |
    |  _   _   _   _  |
    | | | | | | | | | |
    | |_| |_| |_| |_| |
    |      _____      |
    |     |     |     |
    |_____|_____|_____|
{Colors.RESET}"""

ASCII_TROPHY = f"""{Colors.YELLOW}
      ___________
     '._==_==_=_.'
     .-\\:      /-.
    | (|:.     |) |
     '-|:.     |-'
       \\::.    /
        '::. .'
          ) (
        _.' '._
       `-------`
{Colors.RESET}"""

ASCII_WORK = f"""{Colors.GREEN}
   ___________________
  |                   |
  |  [ ] [ ] [ ] [ ]  |
  |  [ ] [ ] [ ] [ ]  |
  |                   |
  |___________________|
      /           \\
     /             \\
    /_______________\\
{Colors.RESET}"""

ASCII_UPGRADE = f"""{Colors.BLUE}
      _______
     |   _   |
     |  (_)  |
     |  ___  |
     | |   | |
     | |___| |
     |_______|
{Colors.RESET}"""

# --- Data Structures ---

@dataclass
class Employee:
    name: str
    role: str
    salary: float
    productivity: float

@dataclass
class Upgrade:
    name: str
    cost: float
    multiplier: float
    purchased: bool = False

@dataclass
class Company:
    name: str
    balance: float = 1000.0
    employees: List[Employee] = field(default_factory=list)
    level: int = 1
    xp: int = 0
    upgrades: Dict[str, Upgrade] = field(default_factory=lambda: {
        "Coffee Machine": Upgrade("Coffee Machine", 500, 1.1),
        "Faster Internet": Upgrade("Faster Internet", 2000, 1.25),
        "Ergonomic Chairs": Upgrade("Ergonomic Chairs", 5000, 1.5),
        "AI Assistant": Upgrade("AI Assistant", 15000, 2.0)
    })

@dataclass
class GameState:
    company: Company
    day: int = 1

# --- Save/Load System ---

SAVE_FILE = "savegame.json"

def save_game(state: GameState):
    with open(SAVE_FILE, "w") as f:
        json.dump(asdict(state), f, indent=4)

def load_game() -> Optional[GameState]:
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
            company_data = data['company']

            employees = [Employee(**e) for e in company_data['employees']]

            upgrades = {}
            for k, v in company_data['upgrades'].items():
                upgrades[k] = Upgrade(**v)

            company = Company(
                name=company_data['name'],
                balance=float(company_data['balance']),
                employees=employees,
                level=int(company_data['level']),
                xp=int(company_data['xp']),
                upgrades=upgrades
            )
            return GameState(company=company, day=int(data['day']))
    except Exception as e:
        print(f"{Colors.RED}Error loading save: {e}{Colors.RESET}")
        return None

# --- Game Logic ---

class TycoonShell(cmd.Cmd):
    intro = f"{Colors.BOLD}{Colors.CYAN}Welcome to Terminal Tycoon!{Colors.RESET}\nType 'help' or '?' to list commands.\n"
    prompt = f"{Colors.BOLD}(tycoon) {Colors.RESET}"

    def __init__(self, state: GameState):
        super().__init__()
        self.state = state

    def do_status(self, arg):
        """Display company status."""
        c = self.state.company
        print(ASCII_OFFICE)
        print(f"{Colors.BOLD}{Colors.UNDERLINE}--- {c.name} ---{Colors.RESET}")
        print(f"{Colors.BLUE}Day:{Colors.RESET} {self.state.day}")
        print(f"{Colors.GREEN}Balance:{Colors.RESET} ${c.balance:.2f}")
        print(f"{Colors.YELLOW}Level:{Colors.RESET} {c.level} (XP: {c.xp}/{c.level*100})")
        print(f"{Colors.CYAN}Employees:{Colors.RESET} {len(c.employees)}")
        for e in c.employees:
            print(f"  - {e.name} ({e.role}): ${e.salary}/day")

        purchased = [u.name for u in c.upgrades.values() if u.purchased]
        if purchased:
            print(f"{Colors.BLUE}Upgrades:{Colors.RESET} {', '.join(purchased)}")
        print()

    def do_work(self, arg):
        """Advance to the next day and earn money."""
        print(ASCII_WORK)

        # Calculate multiplier from upgrades
        multiplier = 1.0
        for u in self.state.company.upgrades.values():
            if u.purchased:
                multiplier *= u.multiplier

        # Base income influenced by level and random market factor
        market_factor = random.uniform(0.8, 1.2)
        base_income = 100 * self.state.company.level * market_factor

        # Employee income
        employee_income = 0
        for e in self.state.company.employees:
            employee_income += e.productivity * 50 * multiplier

        total_income = base_income + employee_income
        expenses = sum(e.salary for e in self.state.company.employees)
        profit = total_income - expenses

        self.state.company.balance += profit
        xp_gain = 10 + len(self.state.company.employees) * 2
        self.state.company.xp += xp_gain
        self.state.day += 1

        print(f"{Colors.BOLD}Day {self.state.day-1} results:{Colors.RESET}")
        print(f"  {Colors.CYAN}Market Factor: {market_factor:.2f}x{Colors.RESET}")
        print(f"  {Colors.GREEN}Income: ${total_income:.2f}{Colors.RESET}")
        print(f"  {Colors.RED}Expenses: ${expenses:.2f}{Colors.RESET}")

        if profit >= 0:
            print(f"  {Colors.GREEN}Net Profit: ${profit:.2f}{Colors.RESET}")
        else:
            print(f"  {Colors.RED}Net Profit: ${profit:.2f}{Colors.RESET}")

        print(f"{Colors.BOLD}Current Balance: ${self.state.company.balance:.2f}{Colors.RESET}")

        # Random Events
        if random.random() < 0.15:
            self.trigger_random_event()

        if self.state.company.xp >= self.state.company.level * 100:
            self.state.company.level += 1
            print(ASCII_TROPHY)
            print(f"{Colors.BOLD}{Colors.YELLOW}LEVEL UP! You are now level {self.state.company.level}{Colors.RESET}")

    def do_hire(self, arg):
        """Hire a new employee."""
        names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Hank", "Ivy", "Jack", "Kevin", "Laura", "Mike", "Nina", "Oscar"]
        roles = ["Developer", "Designer", "Marketer", "Manager", "QA Tester", "Data Scientist"]

        # Candidate cost
        cost = 200 * self.state.company.level
        if self.state.company.balance < cost:
            print(f"{Colors.RED}Not enough money to hire (Need ${cost}).{Colors.RESET}")
            return

        name = random.choice(names)
        role = random.choice(roles)
        salary = random.randint(50, 150) * (1 + (self.state.company.level-1) * 0.2)
        prod = random.uniform(0.5, 2.0) * (1 + (self.state.company.level-1) * 0.1)

        print(f"Candidate: {name} ({role})")
        print(f"  Salary: ${salary:.2f}/day")
        print(f"  Productivity: {prod:.2f}")
        print(f"  Hiring Fee: ${cost}")

        try:
            confirm = input("Hire this person? (y/n): ").strip().lower()
            if confirm == 'y':
                self.state.company.balance -= cost
                new_emp = Employee(name=name, role=role, salary=salary, productivity=prod)
                self.state.company.employees.append(new_emp)
                print(f"{Colors.GREEN}Hired {name}!{Colors.RESET}")
            else:
                print("Declined.")
        except EOFError:
            print("\nDeclined.")

    def do_shop(self, arg):
        """View and buy upgrades."""
        print(ASCII_UPGRADE)
        print(f"{Colors.BOLD}--- UPGRADE SHOP ---{Colors.RESET}")
        print(f"Balance: ${self.state.company.balance:.2f}\n")

        upgrades = list(self.state.company.upgrades.values())
        for i, u in enumerate(upgrades, 1):
            status = f"{Colors.GREEN}[Purchased]{Colors.RESET}" if u.purchased else f"{Colors.YELLOW}${u.cost}{Colors.RESET}"
            print(f"{i}. {u.name:<20} | {u.multiplier}x boost | {status}")

        try:
            choice = input("\nEnter # to buy (or 'q' to exit): ").strip()
            if choice.lower() == 'q':
                return
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(upgrades):
                    u = upgrades[idx]
                    if u.purchased:
                        print(f"{Colors.YELLOW}You already own this.{Colors.RESET}")
                    elif self.state.company.balance >= u.cost:
                        self.state.company.balance -= u.cost
                        u.purchased = True
                        print(f"{Colors.GREEN}Purchased {u.name}!{Colors.RESET}")
                    else:
                        print(f"{Colors.RED}Not enough money!{Colors.RESET}")
                else:
                    print(f"{Colors.RED}Invalid selection.{Colors.RESET}")
        except EOFError:
            print()

    def do_save(self, arg):
        """Save the current game."""
        save_game(self.state)
        print(f"{Colors.GREEN}Game saved successfully.{Colors.RESET}")

    def do_quit(self, arg):
        """Quit the game."""
        print(f"{Colors.CYAN}Goodbye!{Colors.RESET}")
        return True

    def trigger_random_event(self):
        events = [
            ("A viral tweet boosted your brand!", 500, 1.0),
            ("A server crash cost you some revenue.", -300, 1.0),
            ("Employee of the month motivated the team!", 0, 1.2),
            ("Tax season arrived...", -200, 1.0),
            ("Found some spare change in the couch.", 50, 1.0)
        ]
        msg, money, boost = random.choice(events)
        print(f"\n{Colors.YELLOW}{Colors.BOLD}RANDOM EVENT: {msg}{Colors.RESET}")
        if money != 0:
            self.state.company.balance += money
            print(f"{Colors.GREEN if money > 0 else Colors.RED}Balance Change: ${money}{Colors.RESET}")
        if boost != 1.0:
            print(f"{Colors.CYAN}Productivity Boost: {boost}x for tomorrow!{Colors.RESET}")

    def default(self, line):
        print(f"{Colors.RED}Unknown command: {line}{Colors.RESET}")

def start_new_game():
    print(f"\n{Colors.BOLD}{Colors.CYAN}--- STARTING NEW ADVENTURE ---{Colors.RESET}")
    name = input("Enter your company name: ")
    if not name:
        name = "Default Corp"
    company = Company(name=name)
    return GameState(company=company)

def main():
    try:
        print(f"{Colors.BOLD}{Colors.YELLOW}")
        print("  _____                   _             _   _______")
        print(" |_   _|                 (_)           | | |__   __|")
        print("   | | ___ _ __ _ __ ___  _ _ __   __ _| |    | |_   _  ___ ___   ___  _ __")
        print("   | |/ _ \\ '__| '_ ` _ \\| | '_ \\ / _` | |    | | | | |/ __/ _ \\ / _ \\| '_ \\")
        print("   | |  __/ |  | | | | | | | | | | (_| | |    | | |_| | (_| (_) | (_) | | | |")
        print("   \\_/\\___|_|  |_| |_| |_|_|_| |_|\\__,_|_|    |_|\\__, |\\___\\___/ \\___/|_| |_|")
        print("                                                  __/ |")
        print("                                                 |___/")
        print(f"{Colors.RESET}")

        print(f"1. {Colors.GREEN}New Game{Colors.RESET}")
        print(f"2. {Colors.BLUE}Load Game{Colors.RESET}")
        choice = input("> ")

        state = None
        if choice == "2":
            state = load_game()
            if not state:
                print(f"{Colors.YELLOW}No save game found. Starting new game...{Colors.RESET}")

        if not state:
            state = start_new_game()

        shell = TycoonShell(state)
        shell.cmdloop()
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}Game exited via keyboard.{Colors.RESET}")
        sys.exit(0)

if __name__ == "__main__":
    main()
