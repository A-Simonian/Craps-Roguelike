import random

# ─────────────────────────────────────────────
# DICE
# ─────────────────────────────────────────────

def roll_dice():
    """Roll two six-sided dice. Returns (die1, die2, total)."""
    d1 = random.randint(1, 6)
    d2 = random.randint(1, 6)
    return d1, d2, d1 + d2


# ─────────────────────────────────────────────
# GAME STATE
# ─────────────────────────────────────────────
class Run:
    def __init__(self):
        self.level = 1
        self.base_bankroll = 200
        self.base_minimum = 10
        self.base_target = 500
        self.level_multiplier = 0.5
        self.bankroll = self.base_bankroll * (1 + self.level_multiplier * (self.level - 1))
        self.table_minimum = self.base_minimum * (1 + self.level_multiplier * (self.level - 1))
        self.table_target = self.base_target * (1 + self.level_multiplier * (self.level - 1))
        self.game = CrapsGame(self.bankroll, self.table_minimum)

    def check_status(self):
        if self.game.bankroll >= self.table_target:
            return 'advance'
        if self.game.bankroll == 0 and not self.game.any_bet_active():
            return 'bust'
        return 'playing'

    def advance_level(self):
        self.level += 1
        self.bankroll = self.base_bankroll * (1 + self.level_multiplier * (self.level - 1))
        self.table_minimum = self.base_minimum * (1 + self.level_multiplier * (self.level - 1))
        self.table_target = self.base_target * (1 + self.level_multiplier * (self.level - 1))


class CrapsGame:
    """
    Manages the state of a craps game.

    Phases:
      'come_out' - no point established yet
      'point'    - a point has been set, player is trying to hit it
    """

    def __init__(self, bankroll, table_minimum):
        self.phase = 'come_out'
        self.point = None                   # The point number (4,5,6,8,9,10) once set
        self.table_minimum = table_minimum  # Table minimum for the level
        self.bankroll = bankroll            # Player starting bankroll
        self.pass_line_bet = 0              # Amount wagered on the pass line
        self.dont_pass_line_bet = 0         # Amount wagered on the don't pass line
        self.pass_line_odds_bet = 0         # Amount wagered on laying odds on the pass line point
        self.dont_pass_line_odds_bet = 0    # Amount wagered on laying odds on the don't pass line point
        self.place_bets = {4: 0, 5: 0, 6: 0, 8: 0, 9: 0, 10: 0}

    def any_bet_active(self):
        """Returns True if any bet is currently on the table."""
        # Bug fix: must include pass line bets or bust check exits loop too early
        return (self.pass_line_bet > 0 or self.dont_pass_line_bet > 0 or
                self.pass_line_odds_bet > 0 or self.dont_pass_line_odds_bet > 0 or
                any(v > 0 for v in self.place_bets.values()))

    def any_pass_line_bet_active(self):
        """Returns True if a pass or don't pass line bet is active."""
        return self.pass_line_bet > 0 or self.dont_pass_line_bet > 0

    def remove_bet(self, number):
        """Remove a place bet and return the stake to the bankroll."""
        if number not in self.place_bets:
            print("That is not a valid place bet number.")
            return False
        if self.place_bets[number] == 0:
            print(f"No active place bet on {number}.")
            return False
        self.bankroll += self.place_bets[number]
        self.place_bets[number] = 0
        print(f"Bet on {number} removed. Bankroll: ${self.bankroll}")
        return True

    def place_bet(self, number, amount):
        """Place a place bet on a number."""
        if self.phase != 'point':
            print("Place bets can only be placed after the point is established.")
            return False
        if amount > self.bankroll:
            print(f"Not enough funds. Your bankroll: ${self.bankroll}")
            return False
        if amount <= 0:
            print("Bet must be a positive amount.")
            return False
        if number not in self.place_bets:
            print(f"Place bet cannot be placed on {number}.")
            return False
        self.place_bets[number] += amount
        self.bankroll -= amount
        print(f"Place bet placed: ${amount} on {number} | Bankroll: ${self.bankroll}")
        return True

    def place_pass_line_bet(self, amount):
        """Place a pass line bet. Only valid during come-out phase."""
        if self.phase != 'come_out':
            print("Pass line bets can only be placed before the come-out roll.")
            return False
        if amount > self.bankroll:
            print(f"Not enough funds. Your bankroll: ${self.bankroll}")
            return False
        if amount <= 0:
            print("Bet must be a positive amount.")
            return False
        self.pass_line_bet = amount
        self.bankroll -= amount
        print(f"Pass line bet placed: ${amount} | Bankroll: ${self.bankroll}")
        return True

    def place_dont_pass_line_bet(self, amount):
        """Place a don't pass line bet. Only valid during come-out phase."""
        if self.phase != 'come_out':
            print("Don't Pass line bets can only be placed before the come-out roll.")
            return False
        if amount > self.bankroll:
            print(f"Not enough funds. Your bankroll: ${self.bankroll}")
            return False
        if amount <= 0:
            print("Bet must be a positive amount.")
            return False
        self.dont_pass_line_bet = amount
        self.bankroll -= amount
        print(f"Don't Pass line bet placed: ${amount} | Bankroll: ${self.bankroll}")
        return True

    def place_pass_odds_bet(self, amount):
        """Place odds behind the pass line. Only valid in point phase."""
        if self.phase == 'point' and self.pass_line_bet > 0:
            if amount <= (self.pass_line_bet * 2) and amount <= self.bankroll:
                self.pass_line_odds_bet = amount
                self.bankroll -= amount
                print(f"Pass odds placed: ${amount} | Bankroll: ${self.bankroll}")
                return True

    def place_dont_pass_odds_bet(self, amount):
        """Lay odds behind the don't pass. Only valid in point phase."""
        if self.phase == 'point' and self.dont_pass_line_bet > 0:
            if amount <= (self.dont_pass_line_bet * 2) and amount <= self.bankroll:
                self.dont_pass_line_odds_bet = amount
                self.bankroll -= amount
                print(f"Don't Pass odds placed: ${amount} | Bankroll: ${self.bankroll}")
                return True

    def roll(self):
        """Execute a roll and resolve it based on current phase."""
        d1, d2, total = roll_dice()
        print(f"\n  🎲 Rolled: [{d1}] + [{d2}] = {total}")

        if self.phase == 'come_out':
            return self._resolve_come_out(total)
        elif self.phase == 'point':
            return self._resolve_point(total)

    def _resolve_come_out(self, total):
        """
        Come-out roll rules:

        Pass line:   7 or 11 -> wins | 2, 3, 12 -> loses
        Don't pass:  2 or 3  -> wins | 12 -> push | 7 or 11 -> loses
        Either:      anything else -> point is set
        """
        messages = []

        # Resolve pass line
        if self.pass_line_bet > 0:
            if total in (7, 11):
                self.bankroll += self.pass_line_bet * 2
                self.pass_line_bet = 0
                messages.append("Natural! Pass line wins.")
            elif total in (2, 3, 12):
                self.pass_line_bet = 0
                messages.append("Craps! Pass line loses.")

        # Resolve don't pass line
        if self.dont_pass_line_bet > 0:
            if total in (7, 11):
                self.dont_pass_line_bet = 0
                messages.append("Natural! Don't Pass loses.")
            elif total == 12:
                self.bankroll += self.dont_pass_line_bet
                self.dont_pass_line_bet = 0
                messages.append("12 - Bar! Don't Pass is a push (bet returned).")
            elif total in (2, 3):
                self.bankroll += self.dont_pass_line_bet * 2
                self.dont_pass_line_bet = 0
                messages.append("Craps! Don't Pass wins.")

        # Set the point if a pass line bet is still active
        if self.any_pass_line_bet_active():
            self.point = total
            self.phase = 'point'
            messages.append(f"Point is set to {self.point}.")
            if self.pass_line_bet > 0:
                messages.append(f"Hit {self.point} again before a 7 to win.")
            if self.dont_pass_line_bet > 0:
                messages.append(f"A 7 before {self.point} wins for Don't Pass.")

        messages.append(f"Bankroll: ${self.bankroll}")
        return " ".join(messages)

    def _resolve_point(self, total):
        """
        Point phase rules:

        Pass line:    hit the point -> wins (1:1) | roll a 7 -> loses
        Don't pass:   roll a 7 -> wins (1:1)      | hit the point -> loses
        Place bets:   hit the number -> paid, bet stays | roll a 7 -> all lose
        Either:       anything else -> no decision, keep rolling
        """
        messages = []

        # Resolve place bets first (they pay on any hit and stay active)
        if total in self.place_bets and self.place_bets[total] > 0:
            if total in (4, 10):
                self.bankroll += int(self.place_bets[total] * (9/5))
                messages.append(f"Place bet on {total} wins! Paid 9:5.")
            elif total in (5, 9):
                self.bankroll += int(self.place_bets[total] * (7/5))
                messages.append(f"Place bet on {total} wins! Paid 7:5.")
            elif total in (6, 8):
                self.bankroll += int(self.place_bets[total] * (7/6))
                messages.append(f"Place bet on {total} wins! Paid 7:6.")

        if total == self.point:
            if self.pass_line_bet > 0:
                self.bankroll += self.pass_line_bet * 2
                self.pass_line_bet = 0
                messages.append("Point hit! Pass line wins.")
            if self.pass_line_odds_bet > 0:
                if total in (4, 10):
                    self.bankroll += int(self.pass_line_odds_bet + self.pass_line_odds_bet * 2)
                elif total in (5, 9):
                    self.bankroll += int(self.pass_line_odds_bet + self.pass_line_odds_bet * 1.5)
                elif total in (6, 8):
                    self.bankroll += int(self.pass_line_odds_bet + self.pass_line_odds_bet * (6/5))
                self.pass_line_odds_bet = 0
                messages.append("Pass odds paid!")
            if self.dont_pass_line_bet > 0:
                self.dont_pass_line_bet = 0
                self.dont_pass_line_odds_bet = 0
                messages.append("Point hit! Don't Pass loses.")
            self.phase = 'come_out'
            self.point = None

        elif total == 7:
            # Clear all place bets first (always happens on a seven-out)
            for k in self.place_bets:
                self.place_bets[k] = 0
            if self.pass_line_bet > 0:
                self.pass_line_bet = 0
                messages.append("Seven out! Pass line loses.")
            if self.pass_line_odds_bet > 0:
                self.pass_line_odds_bet = 0
            if self.dont_pass_line_bet > 0:
                self.bankroll += self.dont_pass_line_bet * 2
                self.dont_pass_line_bet = 0
                messages.append("Seven out! Don't Pass wins.")
            if self.dont_pass_line_odds_bet > 0:
                if self.point in (4, 10):
                    self.bankroll += int(self.dont_pass_line_odds_bet + self.dont_pass_line_odds_bet * (1/2))
                elif self.point in (5, 9):
                    self.bankroll += int(self.dont_pass_line_odds_bet + self.dont_pass_line_odds_bet * (2/3))
                elif self.point in (6, 8):
                    self.bankroll += int(self.dont_pass_line_odds_bet + self.dont_pass_line_odds_bet * (5/6))
                self.dont_pass_line_odds_bet = 0
                messages.append("Don't Pass odds paid!")
            self.phase = 'come_out'
            self.point = None

        else:
            # No decision — but still report any place bet wins
            if messages:
                messages.append(f"Point is still {self.point}. Bankroll: ${self.bankroll}")
                return " ".join(messages)
            return f"No decision. Point is still {self.point}. Keep rolling."

        messages.append(f"Bankroll: ${self.bankroll}")
        return " ".join(messages)

    def status(self):
        phase_str = "Come-Out Roll" if self.phase == 'come_out' else f"Point Phase (Point: {self.point})"
        print(f"\n  Phase: {phase_str}")
        print(f"  Bankroll:                  ${self.bankroll}")
        print(f"  Pass Line Bet:             ${self.pass_line_bet}")
        print(f"  Don't Pass Line Bet:       ${self.dont_pass_line_bet}")
        print(f"  Pass Line Odds Bet:        ${self.pass_line_odds_bet}")
        print(f"  Don't Pass Line Odds Bet:  ${self.dont_pass_line_odds_bet}")
        for number, amount in self.place_bets.items():
            if amount > 0:
                print(f"  Place Bet {number}:             ${amount}")


# ─────────────────────────────────────────────
# MAIN GAME LOOP
# ─────────────────────────────────────────────

def main():
    print("=" * 45)
    print("       CRAPS - Command Line Edition")
    print("=" * 45)

    run = Run()
    game = run.game

    while game.bankroll > 0 or game.any_bet_active():
        game.status()

        # No pass line bet placed yet — prompt for one
        if game.phase == 'come_out' and not game.any_pass_line_bet_active():
            print("\n  Options: (b)et, (q)uit")
            choice = input("  > ").strip().lower()

            if choice == 'q':
                print(f"\nThanks for playing! Final bankroll: ${game.bankroll}")
                break

            elif choice == 'b':
                print("\n  Bet type: (p)ass line, (d)on't pass")
                bet_choice = input("  > ").strip().lower()

                if bet_choice == 'p':
                    try:
                        amount = int(input("  Pass line bet amount: $"))
                        game.place_pass_line_bet(amount)
                    except ValueError:
                        print("  Enter a valid number.")
                elif bet_choice == 'd':
                    try:
                        amount = int(input("  Don't Pass line bet amount: $"))
                        game.place_dont_pass_line_bet(amount)
                    except ValueError:
                        print("  Enter a valid number.")
                else:
                    print("  Unknown bet type.")
            else:
                print("  Unknown command.")

        # Bet is placed — prompt to roll or take action
        else:
            print("\n  Options: (d)elete place bet, (o)dds, (p)lace, (r)oll, (q)uit")
            choice = input("  > ").strip().lower()

            if choice == 'q':
                print(f"\nThanks for playing! Final bankroll: ${game.bankroll}")
                break

            elif choice == 'd':
                try:
                    number = int(input("  Place bet number to remove: "))
                    game.remove_bet(number)  # method handles invalid numbers cleanly
                    continue
                except ValueError:
                    print("  Enter a valid number.")

            elif choice == 'o' and game.phase == 'point':
                if game.pass_line_odds_bet != 0 or game.dont_pass_line_odds_bet != 0:
                    print("\n  Odds bet already set!")
                    continue
                print("\n  Options: (1)x or (2)x")
                choice = input("  > ").strip().lower()
                if choice == '1':
                    if game.pass_line_bet > 0:
                        game.place_pass_odds_bet(game.pass_line_bet)
                    elif game.dont_pass_line_bet > 0:
                        game.place_dont_pass_odds_bet(game.dont_pass_line_bet)
                    continue
                elif choice == '2':
                    if game.pass_line_bet > 0:
                        game.place_pass_odds_bet(game.pass_line_bet * 2)
                    elif game.dont_pass_line_bet > 0:
                        game.place_dont_pass_odds_bet(game.dont_pass_line_bet * 2)
                    continue
                else:
                    print("  Unknown command.")

            elif choice == 'o' and game.phase != 'point':
                print("\n  Please roll to set the point first!")

            elif choice == 'p':
                try:
                    number = int(input("  Number to place bet on: "))
                    amount = int(input(f"  Place {number} amount: $"))
                    game.place_bet(number, amount)
                except ValueError:
                    print("  Enter a valid number.")

            elif choice == 'r':
                result = game.roll()
                print(f"\n  -> {result}")

                status = run.check_status()

                if status == 'bust':
                    print(f"\n  Bust! You Lost on Level {run.level}! Starting over...")
                    run = Run()
                    game = run.game

                elif status == 'advance':

                    run.advance_level()
                    run.game = CrapsGame(run.bankroll, run.table_minimum)
                    game = run.game
                    print(f"Hooray! You won! Next Level {run.level}")
                    print(f"Next Table Minimum: {run.table_minimum}")
                    print(f"Next Table Target: {run.table_target}")

            else:
                print("  Unknown command.")

    if game.bankroll == 0 and not game.any_bet_active():
        print("\nBust! You're out of money. Better luck next time.")


if __name__ == "__main__":
    main()