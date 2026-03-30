import customtkinter as ctk
import random

# ------------------ DECK ------------------ #

class Deck:
    suits = ['♠', '♥', '♦', '♣']
    ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10',
             'J', 'Q', 'K', 'A']

    def __init__(self):
        self.cards = [(r, s) for r in self.ranks for s in self.suits]
        random.shuffle(self.cards)

    def draw(self):
        return self.cards.pop()


# ------------------ HAND ------------------ #

class Hand:
    def __init__(self):
        self.cards = []

    def add_card(self, card):
        self.cards.append(card)

    def value(self):
        value = 0
        aces = 0

        for rank, _ in self.cards:
            if rank in ['J', 'Q', 'K']:
                value += 10
            elif rank == 'A':
                value += 11
                aces += 1
            else:
                value += int(rank)

        while value > 21 and aces:
            value -= 10
            aces -= 1

        return value

    def display(self, hide_first=False):
        if hide_first and len(self.cards) > 0:
            return f"{self.cards[0][0]}{self.cards[0][1]} ??"
        return " ".join(f"{r}{s}" for r, s in self.cards)

    def is_blackjack(self):
        return len(self.cards) == 2 and self.value() == 21


# ------------------ PLAYER ------------------ #

class Player:
    def __init__(self, points=1000):
        self.points = points
        self.hand = Hand()

    def can_bet(self, amount):
        return 0 < amount <= self.points

    def reset_hand(self):
        self.hand = Hand()


# ------------------ GAME LOGIC ------------------ #

class BlackjackGame:
    def __init__(self):
        self.player = Player(1000)
        self.dealer = Player(1000)
        self.deck = Deck()
        self.current_bet = 0

    def start_round(self, bet):
        self.deck = Deck()
        self.player.reset_hand()
        self.dealer.reset_hand()
        self.current_bet = bet

        # Deduct points
        self.player.points -= bet
        self.dealer.points -= bet

        for _ in range(2):
            self.player.hand.add_card(self.deck.draw())
            self.dealer.hand.add_card(self.deck.draw())


# ------------------ UI ------------------ #

class BlackjackUI:
    def __init__(self, root):
        self.root = root
        self.game = BlackjackGame()
        self.in_round = False

        self.root.title("Blackjack")

        # 🟢 Points display
        self.player_points_label = ctk.CTkLabel(root, text="")
        self.player_points_label.pack(pady=5)

        self.dealer_points_label = ctk.CTkLabel(root, text="")
        self.dealer_points_label.pack(pady=5)

        # Cards
        self.dealer_label = ctk.CTkLabel(root, text="")
        self.dealer_label.pack(pady=5)

        self.player_label = ctk.CTkLabel(root, text="")
        self.player_label.pack(pady=5)

        # 🟡 Blackjack banner
        self.blackjack_label = ctk.CTkLabel(
            root,
            text="",
            text_color="gold",
            font=("Arial", 32, "bold")
        )
        self.blackjack_label.pack(pady=5)

        self.result_label = ctk.CTkLabel(root, text="")
        self.result_label.pack(pady=5)

        # Bet input
        self.bet_entry = ctk.CTkEntry(root, placeholder_text="Enter points to bet")
        self.bet_entry.pack(pady=5)

        self.bet_btn = ctk.CTkButton(root, text="Start Round", command=self.start)
        self.bet_btn.pack(pady=5)

        # Actions
        self.hit_btn = ctk.CTkButton(root, text="Hit", command=self.hit, state="disabled")
        self.hit_btn.pack(pady=5)

        self.stand_btn = ctk.CTkButton(root, text="Stand", command=self.stand, state="disabled")
        self.stand_btn.pack(pady=5)

        self.update_ui()

    # ------------------ GAME FLOW ------------------ #

    def start(self):
        if self.in_round:
            return

        self.blackjack_label.configure(text="")

        try:
            bet = int(self.bet_entry.get())
        except:
            self.result_label.configure(text="Invalid bet")
            return

        if not self.game.player.can_bet(bet):
            self.result_label.configure(text="Invalid or insufficient points")
            return

        if bet > self.game.dealer.points:
            self.result_label.configure(text="Dealer cannot cover bet")
            return

        self.game.start_round(bet)
        self.in_round = True

        self.bet_btn.configure(state="disabled")
        self.hit_btn.configure(state="normal")
        self.stand_btn.configure(state="normal")

        self.update_ui()

        player_bj = self.game.player.hand.is_blackjack()
        dealer_bj = self.game.dealer.hand.is_blackjack()

        if player_bj and dealer_bj:
            self.game.player.points += self.game.current_bet
            self.game.dealer.points += self.game.current_bet
            self.end_round("Both have Blackjack! Tie.", True)
            return

        if player_bj:
            self.blackjack_label.configure(text="BLACKJACK")
            win = int(self.game.current_bet * 2.5)
            self.game.player.points += win
            self.game.dealer.points -= int(self.game.current_bet * 1.5)
            self.end_round("BLACKJACK! You win!", True)
            return

        if dealer_bj:
            self.blackjack_label.configure(text="BLACKJACK")
            self.end_round("Dealer has Blackjack!", True)
            return

    def hit(self):
        if not self.in_round:
            return

        self.game.player.hand.add_card(self.game.deck.draw())
        self.update_ui()

        if self.game.player.hand.value() > 21:
            self.end_round("Bust! Dealer wins.", True)
        elif self.game.player.hand.value() == 21:
            self.stand()

    def stand(self):
        if not self.in_round:
            return

        while self.game.dealer.hand.value() < 17:
            self.game.dealer.hand.add_card(self.game.deck.draw())

        p = self.game.player.hand.value()
        d = self.game.dealer.hand.value()

        if d > 21 or p > d:
            self.game.player.points += self.game.current_bet * 2
            msg = "You win!"
        elif d > p:
            msg = "Dealer wins!"
        else:
            self.game.player.points += self.game.current_bet
            self.game.dealer.points += self.game.current_bet
            msg = "It's a tie!"

        self.end_round(msg, True)

    def end_round(self, message, reveal=False):
        self.result_label.configure(text=message)

        self.hit_btn.configure(state="disabled")
        self.stand_btn.configure(state="disabled")
        self.bet_btn.configure(state="normal")

        self.bet_entry.delete(0, ctk.END)

        self.in_round = False
        self.update_ui(show_dealer=reveal)

    # ------------------ UI UPDATE ------------------ #

    def update_ui(self, show_dealer=False):
        self.player_points_label.configure(
            text=f"Player Points: {self.game.player.points}"
        )

        self.dealer_points_label.configure(
            text=f"Dealer Points: {self.game.dealer.points}"
        )

        self.player_label.configure(
            text=f"Player: {self.game.player.hand.display()} "
                 f"({self.game.player.hand.value()})"
        )

        if show_dealer:
            dealer_text = self.game.dealer.hand.display()
            dealer_text += f" ({self.game.dealer.hand.value()})"
        else:
            dealer_text = self.game.dealer.hand.display(True)

        self.dealer_label.configure(text=f"Dealer: {dealer_text}")


# ------------------ RUN ------------------ #

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
app = BlackjackUI(root)
root.mainloop()