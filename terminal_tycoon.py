import os
import json
import random
import time
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
import cmd
import sys
import datetime

# --- Data Structures ---

@dataclass
class TeamMember:
    role: str
    salary: int
    description: str

@dataclass
class Upgrade:
    name: str
    cost: int
    description: str

@dataclass
class GameState:
    founder_name: str = ""
    company_name: str = ""
    product_category: str = ""
    month: int = 1
    cash: int = 500
    users: int = 0
    revenue: int = 0
    costs: int = 10
    energy: int = 100
    hype: int = 5
    quality: int = 10
    stability: int = 20
    reputation: int = 10
    community: int = 5
    team_size: int = 1
    company_level: str = "Garage"
    unlocked_upgrades: List[str] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)
    active_modifiers: List[str] = field(default_factory=list)
    failed_launches: int = 0
    total_launches: int = 0
    team: List[str] = field(default_factory=list) # List of role names
    pmf_score: int = 0 # Hidden score

@dataclass
class FounderProfile:
    total_companies_founded: int = 0
    best_company_name: str = ""
    total_revenue_across_runs: int = 0
    favorite_category: str = ""
    total_achievements_discovered: int = 0

@dataclass
class Codex:
    events: List[str] = field(default_factory=list)
    upgrades: List[str] = field(default_factory=list)
    teammates: List[str] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)
    product_categories: List[str] = field(default_factory=list)

# --- Global Constants & Content ---
SAVE_DIR = "terminal_tycoon_data"
SAVE_FILE = os.path.join(SAVE_DIR, "save.json")
BEST_COMPANIES_FILE = os.path.join(SAVE_DIR, "best_companies.json")
CODEX_FILE = os.path.join(SAVE_DIR, "codex.json")
FOUNDER_PROFILE_FILE = os.path.join(SAVE_DIR, "founder_profile.json")

PRODUCT_CATEGORIES = [
    "AI tool", "terminal app", "Roblox game", "creator tool",
    "SaaS dashboard", "indie game", "local business tool", "open-source dev tool"
]

# --- Save/Load Architecture ---

def ensure_save_dir():
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)

def load_json(filepath, default_obj):
    ensure_save_dir()
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                return data
        except json.JSONDecodeError:
            return default_obj
    return default_obj

def save_json(filepath, data):
    ensure_save_dir()
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

def load_game() -> Optional[GameState]:
    data = load_json(SAVE_FILE, None)
    if data:
        return GameState(**data)
    return None

def save_game(state: GameState):
    save_json(SAVE_FILE, asdict(state))

def load_codex() -> Codex:
    data = load_json(CODEX_FILE, asdict(Codex()))
    return Codex(**data)

def save_codex(codex: Codex):
    save_json(CODEX_FILE, asdict(codex))

def load_founder_profile() -> FounderProfile:
    data = load_json(FOUNDER_PROFILE_FILE, asdict(FounderProfile()))
    return FounderProfile(**data)

def save_founder_profile(profile: FounderProfile):
    save_json(FOUNDER_PROFILE_FILE, asdict(profile))

def load_best_companies() -> List[Dict]:
    return load_json(BEST_COMPANIES_FILE, [])

def save_best_companies(companies: List[Dict]):
    save_json(BEST_COMPANIES_FILE, companies)



# --- Data for Events, Upgrades, Teammates ---

UPGRADES = [
    Upgrade("better landing page", 200, "Improves hype and users slightly."),
    Upgrade("premium template pack", 300, "Increases revenue potential."),
    Upgrade("community Discord", 100, "Boosts community and reputation."),
    Upgrade("analytics dashboard", 400, "Better insights, boosts quality."),
    Upgrade("onboarding guide", 250, "Increases user retention (stability)."),
    Upgrade("mobile-friendly UI", 500, "Huge boost to hype and quality."),
    Upgrade("docs overhaul", 150, "Boosts reputation significantly."),
    Upgrade("bug bash week", 200, "Boosts stability significantly."),
    Upgrade("dark mode", 300, "Everyone loves dark mode. Hype++"),
    Upgrade("plugin system", 800, "Massive community boost."),
    Upgrade("CLI installer", 100, "Easier onboarding. Quality++"),
    Upgrade("GitHub Pages demo", 50, "Tiny hype boost."),
    Upgrade("tutorial videos", 400, "Improves reputation and community."),
    Upgrade("support page", 150, "Slight stability and rep boost."),
    Upgrade("donation button", 50, "Might get some extra cash."),
    Upgrade("roadmap board", 100, "Builds community trust.")
]

TEAMMATES = [
    TeamMember("developer", 2000, "Builds features faster. Costs 2k/mo."),
    TeamMember("designer", 1800, "Improves quality and hype. Costs 1.8k/mo."),
    TeamMember("marketer", 1500, "Boosts hype and users. Costs 1.5k/mo."),
    TeamMember("support helper", 800, "Improves stability and rep. Costs 800/mo."),
    TeamMember("community manager", 1200, "Grows community quickly. Costs 1.2k/mo."),
    TeamMember("security friend", 2500, "Prevents bad server events. Costs 2.5k/mo."),
    TeamMember("docs wizard", 1000, "Constantly improves reputation. Costs 1k/mo."),
    TeamMember("automation gremlin", 500, "Sometimes fixes bugs, sometimes breaks things. Costs 500/mo.")
]

CHAOS_EVENTS = [
    {"name": "viral TikTok", "desc": "A random teenager reviewed your app on TikTok. It's going viral!", "hype": 30, "users": 100, "cash": 0, "energy": -10},
    {"name": "server crash", "desc": "Your database ran out of memory.", "stability": -20, "reputation": -10, "energy": -20},
    {"name": "angry users", "desc": "A bug deleted user data. They are angry on Twitter.", "reputation": -20, "users": -50, "energy": -30},
    {"name": "helpful mentor", "desc": "An experienced founder gave you great advice over coffee.", "quality": 10, "energy": 20},
    {"name": "competitor launches", "desc": "A VC-backed clone of your product just launched.", "hype": -10, "users": -20},
    {"name": "bug explosion", "desc": "You pushed to prod on a Friday. Oops.", "stability": -30, "energy": -15},
    {"name": "influencer shoutout", "desc": "A tech YouTuber mentioned your tool.", "hype": 20, "users": 50},
    {"name": "investor email", "desc": "A VC emailed you. You ignored it, but feel cool.", "energy": 10, "hype": 5},
    {"name": "Roblox community discovers you", "desc": "Thousands of 12-year-olds are using your app.", "users": 200, "stability": -10, "cash": 50},
    {"name": "open-source contributor helps", "desc": "Someone submitted a massive PR fixing all your typos.", "quality": 5, "community": 10},
    {"name": "payment provider outage", "desc": "Stripe went down. You lost some revenue.", "cash": -100, "energy": -5},
    {"name": "app store feature", "desc": "You got featured on a startup directory!", "hype": 15, "users": 80},
    {"name": "hacker news spike", "desc": "You are on the front page of Hacker News!", "hype": 40, "users": 150, "stability": -15},
    {"name": "Discord raid", "desc": "Spammers attacked your community.", "community": -15, "energy": -10},
    {"name": "dramatic rewrite temptation", "desc": "You spent a week rewriting in Rust for no reason.", "energy": -20, "quality": 5, "stability": -5},
    {"name": "bad review", "desc": "Someone left a 1-star review because they forgot their password.", "reputation": -5},
    {"name": "wholesome testimonial", "desc": "A user sent a beautiful email about how your app helped them.", "energy": 30, "reputation": 10},
    {"name": "sponsor offer", "desc": "A dev tools company wants to sponsor your README.", "cash": 500, "reputation": -5},
    {"name": "security scare", "desc": "Someone found an exposed API key. You fixed it quickly.", "stability": -10, "energy": -25},
    {"name": "domain name drama", "desc": "You forgot to renew your domain. It cost extra to get it back.", "cash": -200, "energy": -10},
    {"name": "school/work distraction", "desc": "Real life got in the way. You couldn't work much.", "energy": -20},
    {"name": "caffeine miracle", "desc": "You found the perfect coffee blend. Productivity spike!", "energy": 40, "quality": 10},
    {"name": "laptop almost dies", "desc": "You spilled water near your laptop. Stress level 9000.", "energy": -30},
    {"name": "friend shares your app", "desc": "A friend shared it on LinkedIn. A few professionals signed up.", "users": 10, "reputation": 5},
    {"name": "accidental demo goes viral", "desc": "You posted a screen recording with a funny typo. People loved it.", "hype": 25, "community": 15}
]

# --- Categories Stats ---
CATEGORY_STARTING_STATS = {
    "AI tool": {"hype": 20, "stability": 5, "costs": 50, "reputation": 5},
    "terminal app": {"hype": 2, "stability": 40, "costs": 5, "reputation": 15},
    "Roblox game": {"hype": 15, "stability": 10, "costs": 10, "community": 20},
    "creator tool": {"hype": 10, "stability": 15, "costs": 15, "reputation": 10},
    "SaaS dashboard": {"hype": 5, "stability": 25, "costs": 20, "reputation": 15},
    "indie game": {"hype": 15, "stability": 10, "costs": 10, "reputation": 10, "energy": 80},
    "local business tool": {"hype": 2, "stability": 25, "costs": 15, "reputation": 10},
    "open-source dev tool": {"hype": 5, "stability": 20, "costs": 5, "reputation": 25, "community": 15}
}

# --- Game Engine & Menus ---

def print_banner():
    print("========================================")
    print("        TERMINAL TYCOON CLI")
    print("========================================")
    print("Start as a broke solo founder. Build")
    print("fake products, survive chaos, become a")
    print("Terminal Unicorn.")
    print("========================================\n")

class MainMenu(cmd.Cmd):
    prompt = "> "

    def __init__(self):
        super().__init__()
        self.intro = "Welcome to the Main Menu. Type 'help' to see commands."

    def do_new(self, arg):
        """Start a New Company"""
        print("\n--- New Company ---")
        founder = input("Enter Founder Name: ").strip()
        if not founder: founder = "Alex"

        company = input("Enter Company Name: ").strip()
        if not company: company = "DevTools Inc"

        print("\nChoose Product Category:")
        for i, cat in enumerate(PRODUCT_CATEGORIES, 1):
            print(f"{i}. {cat}")

        cat_choice = input("> ").strip()
        category = PRODUCT_CATEGORIES[0]
        if cat_choice.isdigit() and 1 <= int(cat_choice) <= len(PRODUCT_CATEGORIES):
            category = PRODUCT_CATEGORIES[int(cat_choice) - 1]
        else:
            print("Invalid choice, defaulting to AI tool.")
            category = "AI tool"

        print(f"\nYou are {founder}, solo founder of {company}.")
        print(f"You are building a {category} in your terminal garage.")
        print("Let's get to work.\n")

        # Initialize stats
        state = GameState(founder_name=founder, company_name=company, product_category=category)
        stats = CATEGORY_STARTING_STATS.get(category, {})
        for k, v in stats.items():
            setattr(state, k, v)

        # Update Codex and Founder Profile
        codex = load_codex()
        if category not in codex.product_categories:
            codex.product_categories.append(category)
            save_codex(codex)

        profile = load_founder_profile()
        profile.total_companies_founded += 1
        save_founder_profile(profile)

        save_game(state)
        GameMenu(state).cmdloop()

    def do_continue(self, arg):
        """Continue Company"""
        state = load_game()
        if state:
            print(f"Loaded {state.company_name} (Month {state.month})...")
            GameMenu(state).cmdloop()
        else:
            print("No saved game found.")

    def do_profile(self, arg):
        """View Founder Profile"""
        profile = load_founder_profile()
        print("\n--- Founder Profile ---")
        print(f"Total Companies Founded: {profile.total_companies_founded}")
        print(f"Best Company: {profile.best_company_name or 'None'}")
        print(f"Total Virtual Revenue: ${profile.total_revenue_across_runs}")
        print(f"Favorite Category: {profile.favorite_category or 'None'}")
        print(f"Achievements Discovered: {profile.total_achievements_discovered}")
        print("-----------------------\n")

    def do_best(self, arg):
        """Best Companies"""
        best = load_best_companies()
        print("\n--- Best Companies ---")
        if not best:
            print("No companies finished yet.")
        else:
            for b in best:
                print(f"{b['company_name']} by {b['founder_name']} | {b['product_category']}")
                print(f"Months: {b['final_month']} | Rev: ${b['monthly_revenue']}/mo | Users: {b['users']}")
                print(f"Result: {b['result']} | Date: {b['timestamp']}")
                print("-")
        print("----------------------\n")

    def do_codex(self, arg):
        """View Codex"""
        codex = load_codex()
        print("\n--- Codex ---")
        print(f"Events: {len(codex.events)} discovered")
        print(f"Upgrades: {len(codex.upgrades)} discovered")
        print(f"Teammates: {len(codex.teammates)} discovered")
        print(f"Achievements: {len(codex.achievements)} discovered")
        print(f"Categories: {len(codex.product_categories)} discovered")
        print("-------------\n")

    def do_help(self, arg):
        """Show help"""
        print("\n--- Help ---")
        print("Commands:")
        print("new      - Start a new company")
        print("continue - Continue your saved game")
        print("profile  - View your founder profile stats")
        print("best     - View best companies leaderboard")
        print("codex    - View discovered items")
        print("quit     - Exit the game")
        print("------------\n")

    def do_quit(self, arg):
        """Quit the game"""
        print("Thanks for playing!")
        sys.exit(0)

    def do_EOF(self, arg):
        """Quit the game (Ctrl+D)"""
        print("\nThanks for playing!")
        sys.exit(0)

    def emptyline(self):
        pass

class GameMenu(cmd.Cmd):
    prompt = "> "

    def __init__(self, state: GameState):
        super().__init__()
        self.state = state
        self.intro = f"Welcome back to {self.state.company_name}."
        self.print_dashboard()

    def print_dashboard(self):
        s = self.state
        print(f"\n----------------------------------------")
        print(f"Month {s.month} | Level: {s.company_level}")
        print(f"Cash: ${s.cash} | Users: {s.users} | Rev: ${s.revenue}/mo | Costs: ${s.costs}/mo")
        print(f"Energy: {s.energy}% | Hype: {s.hype} | Qual: {s.quality} | Stab: {s.stability} | Rep: {s.reputation}")
        print(f"----------------------------------------")
        print("Choose action:")
        print("1. build (build feature)")
        print("2. fix (fix bugs)")
        print("3. market (market product)")
        print("4. talk (talk to users)")
        print("5. design (improve design)")
        print("6. docs (write docs)")
        print("7. open (open source something)")
        print("8. rest")
        print("9. hire (hire teammate)")
        print("10. launch (launch update)")
        print("11. upgrades (view upgrades)")
        print("12. team (view team)")
        print("save (save and quit)")

    def trigger_event(self):
        if random.random() < 0.35: # 35% chance of an event each month
            event = random.choice(CHAOS_EVENTS)
            print(f"\n*** CHAOS EVENT: {event['name']} ***")
            print(event['desc'])

            if 'hype' in event: self.state.hype += event['hype']
            if 'users' in event: self.state.users = max(0, self.state.users + event['users'])
            if 'cash' in event: self.state.cash += event['cash']
            if 'energy' in event: self.state.energy = min(100, self.state.energy + event['energy'])
            if 'stability' in event: self.state.stability += event['stability']
            if 'reputation' in event: self.state.reputation += event['reputation']
            if 'quality' in event: self.state.quality += event['quality']
            if 'community' in event: self.state.community += event['community']

            codex = load_codex()
            if event['name'] not in codex.events:
                codex.events.append(event['name'])
                save_codex(codex)

            print("-" * 30)

    def end_month(self):
        # Update monthly stats
        self.state.cash += self.state.revenue
        self.state.cash -= self.state.costs
        self.state.month += 1

        # Teammate effects
        if "developer" in self.state.team: self.state.quality += 2
        if "designer" in self.state.team: self.state.quality += 1; self.state.hype += 1
        if "marketer" in self.state.team: self.state.hype += 2; self.state.users += 5
        if "support helper" in self.state.team: self.state.stability += 2; self.state.reputation += 1
        if "community manager" in self.state.team: self.state.community += 3
        if "docs wizard" in self.state.team: self.state.reputation += 2
        if "automation gremlin" in self.state.team:
            if random.random() < 0.5:
                self.state.stability += 5
            else:
                self.state.stability -= 3

        self.trigger_event()

        self.check_achievements()

        # Check game over conditions
        if self.state.cash <= -500:
            self.game_over("You ran out of cash and went bankrupt.")
            return
        if self.state.energy <= 0:
            self.game_over("You burned out completely and had to shut down.")
            return
        if self.state.reputation <= -50:
            self.game_over("Your reputation was destroyed. No one will use your product.")
            return

        # Check victory conditions
        if self.state.revenue >= 100000 or (self.state.users > 500000 and self.state.reputation > 80):
            if "become a Terminal Unicorn" not in self.state.achievements:
                self.state.achievements.append("become a Terminal Unicorn")
            self.victory()
            return

        save_game(self.state)
        self.print_dashboard()

    def game_over(self, reason):
        print("\n" + "="*40)
        print("             GAME OVER")
        print("="*40)
        print(f"Reason: {reason}")
        print(f"Final Month: {self.state.month}")
        print(f"Final Users: {self.state.users}")
        print(f"Final Revenue: ${self.state.revenue}/mo")
        print("="*40)

        self.record_best_company("Game Over")

        # Delete save file to force a new game
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)

        print("\nReturning to Main Menu...")
        sys.exit(0)

    def victory(self):
        print("\n" + "="*40)
        print("      VICTORY - TERMINAL UNICORN")
        print("="*40)
        print("Congratulations! You built a massive company.")
        print(f"Final Month: {self.state.month}")
        print(f"Final Users: {self.state.users}")
        print(f"Final Revenue: ${self.state.revenue}/mo")
        print("="*40)

        self.record_best_company("Victory")

        # Delete save file
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)

        print("\nReturning to Main Menu...")
        sys.exit(0)

    def record_best_company(self, result):
        best = load_best_companies()
        record = {
            "company_name": self.state.company_name,
            "founder_name": self.state.founder_name,
            "product_category": self.state.product_category,
            "final_month": self.state.month,
            "users": self.state.users,
            "monthly_revenue": self.state.revenue,
            "virtual_cash": self.state.cash,
            "achievements": self.state.achievements,
            "result": result,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        best.append(record)
        # Keep top 10 by revenue
        best.sort(key=lambda x: x["monthly_revenue"], reverse=True)
        best = best[:10]
        save_best_companies(best)

        profile = load_founder_profile()
        profile.total_revenue_across_runs += self.state.revenue

        if not profile.best_company_name or record["monthly_revenue"] > profile.total_revenue_across_runs: # simplified best company tracker
             profile.best_company_name = self.state.company_name

        save_founder_profile(profile)

    def check_achievements(self):
        new_achievements = []
        s = self.state
        if s.users >= 10 and "first 10 users" not in s.achievements: new_achievements.append("first 10 users")
        if s.users >= 100 and "first 100 users" not in s.achievements: new_achievements.append("first 100 users")
        if s.users >= 1000 and "first 1,000 users" not in s.achievements: new_achievements.append("first 1,000 users")
        if s.revenue >= 100 and "first $100 virtual revenue" not in s.achievements: new_achievements.append("first $100 virtual revenue")
        if s.revenue >= 1000 and "first $1,000 virtual revenue" not in s.achievements: new_achievements.append("first $1,000 virtual revenue")
        if s.team_size > 1 and "first hire" not in s.achievements: new_achievements.append("first hire")
        if s.revenue >= 10000 and "reach $10k monthly revenue" not in s.achievements: new_achievements.append("reach $10k monthly revenue")
        if s.revenue >= 100000 and "reach $100k monthly revenue" not in s.achievements: new_achievements.append("reach $100k monthly revenue")

        if new_achievements:
            print("\n*** ACHIEVEMENTS UNLOCKED ***")
            for a in new_achievements:
                print(f"- {a}")
                s.achievements.append(a)

            codex = load_codex()
            profile = load_founder_profile()
            for a in new_achievements:
                if a not in codex.achievements:
                    codex.achievements.append(a)
                    profile.total_achievements_discovered += 1
            save_codex(codex)
            save_founder_profile(profile)
            print("*" * 29)

    def do_launch(self, arg):
        """launch update"""
        print("\n--- Launching Update! ---")
        self.state.total_launches += 1

        score = self.state.quality * 2 + self.state.hype * 1.5 + self.state.stability * 1.2 + self.state.reputation + self.state.community

        # Calculate PMF
        pmf_base = self.state.quality + self.state.reputation + (self.state.users / 100)
        if pmf_base > 150:
            self.state.pmf_score = min(100, self.state.pmf_score + 10)
            if self.state.pmf_score > 50 and "reach product-market fit" not in self.state.achievements:
                self.state.achievements.append("reach product-market fit")
                print(">>> YOU HAVE REACHED PRODUCT-MARKET FIT! Growth will now accelerate. <<<")

        # Apply PMF multiplier
        multiplier = 1.0 + (self.state.pmf_score / 100.0)

        if self.state.stability < 10:
            print("Result: BROKEN LAUNCH")
            print("Your servers crashed immediately. Users are angry.")
            self.state.failed_launches += 1
            self.state.reputation -= 15
            self.state.users = max(0, self.state.users - 20)
            self.state.hype = max(0, self.state.hype - 10)
        elif score < 100:
            print("Result: QUIET LAUNCH")
            print("Only a few people noticed.")
            self.state.users += int(10 * multiplier)
            self.state.hype += 5
        elif score < 300:
            print("Result: DECENT LAUNCH")
            print("You got some solid traction.")
            self.state.users += int(50 * multiplier)
            self.state.hype += 15
            self.state.revenue += int(10 * multiplier)
        elif score < 600:
            print("Result: STRONG LAUNCH")
            print("Great reception! People love it.")
            self.state.users += int(200 * multiplier)
            self.state.hype += 30
            self.state.revenue += int(50 * multiplier)
            self.state.reputation += 10
        else:
            print("Result: VIRAL LAUNCH")
            print("You broke the internet! Everyone is talking about it.")
            self.state.users += int(1000 * multiplier)
            self.state.hype += 50
            self.state.revenue += int(200 * multiplier)
            self.state.reputation += 20
            if "first viral launch" not in self.state.achievements:
                self.state.achievements.append("first viral launch")

        # Upgrades affect revenue directly
        if "premium template pack" in self.state.unlocked_upgrades:
            self.state.revenue += int(self.state.users * 0.05)
        if "donation button" in self.state.unlocked_upgrades:
            self.state.cash += int(self.state.users * 0.01)

        self.state.energy -= 30
        self.end_month()

    def do_build(self, arg):
        """build feature"""
        print("\nYou spent the month building features.")
        self.state.quality += random.randint(3, 8)
        self.state.stability -= random.randint(1, 4)
        self.state.energy -= 15
        self.end_month()

    def do_fix(self, arg):
        """fix bugs"""
        print("\nYou spent the month fixing bugs.")
        self.state.stability += random.randint(5, 10)
        self.state.energy -= 10
        self.end_month()

    def do_market(self, arg):
        """market product"""
        print("\nYou spent the month marketing.")
        if self.state.quality > 20:
            self.state.hype += random.randint(5, 15)
        else:
            print("Marketing isn't very effective with a low quality product.")
            self.state.hype += random.randint(1, 5)
        self.state.energy -= 15
        self.state.cash -= 20 # Marketing cost
        self.end_month()

    def do_talk(self, arg):
        """talk to users"""
        print("\nYou spent the month talking to users.")
        self.state.reputation += random.randint(2, 6)
        self.state.quality += random.randint(1, 3)
        self.state.energy -= 10
        self.end_month()

    def do_design(self, arg):
        """improve design"""
        print("\nYou spent the month improving design.")
        self.state.quality += random.randint(2, 5)
        self.state.hype += random.randint(1, 3)
        self.state.energy -= 15
        self.end_month()

    def do_docs(self, arg):
        """write docs"""
        print("\nYou spent the month writing docs.")
        self.state.reputation += random.randint(3, 7)
        self.state.community += random.randint(2, 5)
        self.state.energy -= 10
        self.end_month()

    def do_open(self, arg):
        """open source something"""
        print("\nYou open sourced a small tool.")
        self.state.community += random.randint(5, 12)
        self.state.reputation += random.randint(2, 5)
        self.state.energy -= 15
        self.end_month()

    def do_rest(self, arg):
        """rest and recover energy"""
        print("\nYou took a month off to rest.")
        self.state.energy = min(100, self.state.energy + 40)
        self.end_month()

    def do_hire(self, arg):
        """hire teammate"""
        print("\n--- Available Teammates ---")
        for i, t in enumerate(TEAMMATES, 1):
            status = "Hired" if t.role in self.state.team else f"${t.salary}/mo"
            print(f"{i}. {t.role} - {status}\n   {t.description}")

        choice = input("\nEnter number to hire (or enter to cancel): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(TEAMMATES):
            t = TEAMMATES[int(choice) - 1]
            if t.role in self.state.team:
                print(f"You already hired the {t.role}.")
            else:
                self.state.team.append(t.role)
                self.state.costs += t.salary
                self.state.team_size += 1
                print(f"Hired {t.role}! Monthly costs increased by ${t.salary}.")

                codex = load_codex()
                if t.role not in codex.teammates:
                    codex.teammates.append(t.role)
                    save_codex(codex)
        else:
            print("Cancelled.")

    def do_upgrades(self, arg):
        """view and buy upgrades"""
        print("\n--- Available Upgrades ---")
        available = [u for u in UPGRADES if u.name not in self.state.unlocked_upgrades]
        if not available:
            print("You have unlocked all upgrades!")
            return

        for i, u in enumerate(available, 1):
            print(f"{i}. {u.name} - ${u.cost}\n   {u.description}")

        choice = input("\nEnter number to buy (or enter to cancel): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(available):
            u = available[int(choice) - 1]
            if self.state.cash >= u.cost:
                self.state.cash -= u.cost
                self.state.unlocked_upgrades.append(u.name)
                print(f"Purchased {u.name} for ${u.cost}!")

                # Apply instant upgrade effects
                if "hype" in u.description.lower(): self.state.hype += 10
                if "quality" in u.description.lower(): self.state.quality += 10
                if "stability" in u.description.lower(): self.state.stability += 10
                if "reputation" in u.description.lower(): self.state.reputation += 10
                if "community" in u.description.lower(): self.state.community += 10

                codex = load_codex()
                if u.name not in codex.upgrades:
                    codex.upgrades.append(u.name)
                    save_codex(codex)
            else:
                print(f"Not enough cash! You need ${u.cost}.")
        else:
            print("Cancelled.")

    def do_team(self, arg):
        """view current team"""
        print("\n--- Your Team ---")
        print(f"Size: {self.state.team_size}")
        print("Founder: You")
        for member in self.state.team:
            print(f"- {member}")
        print("-----------------")

    def do_save(self, arg):
        """Save and quit to main menu"""
        save_game(self.state)
        print("Game saved.")
        return True

    def do_EOF(self, arg):
        """Quit the game (Ctrl+D)"""
        save_game(self.state)
        print("\nGame saved. Returning to main menu.")
        return True

    def emptyline(self):
        pass


def main():
    print_banner()
    try:
        MainMenu().cmdloop()
    except KeyboardInterrupt:
        print("\nThanks for playing!")
        sys.exit(0)

if __name__ == "__main__":
    main()
