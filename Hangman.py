import tkinter as tk
from tkinter import messagebox
import pandas as pd
import random
from sklearn.utils import shuffle
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend suitable for integration with Tkinter
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------------------------
# Preparing sentence data using pandas
# ---------------------------
sentences_df = pd.DataFrame({
    "sentence": [
        "machine learning",
        "openai chatgpt",
        "data science",
        "python programming",
        "artificial intelligence",
        "hangman game",
        "deep learning",
        "neural network",
        "computer vision",
        "natural language processing",
    ]
})

# ---------------------------
# Game function and drawing control
# ---------------------------
class HangmanGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Hangman Game")
        self.root.geometry("950x600")
        self.root.resizable(False, False)

        # Set up panel data
        self.setup_game_variables()
        self.create_widgets()
        self.new_game()

    def setup_game_variables(self):
        # Select a random sentence using sklearn.shuffle
        df = shuffle(sentences_df)
        self.secret = df.iloc[0, 0].lower()
        self.guessed = set()
        self.wrong_attempts = 0
        self.max_attempts = 6
        self.all_guesses = []

    def create_widgets(self):
        # Top area — status sentence
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10)

        self.label_title = tk.Label(top_frame, text="Hangman Game", font=("Arial", 20, "bold"))
        self.label_title.pack()

        self.mask_var = tk.StringVar()
        self.mask_label = tk.Label(self.root, textvariable=self.mask_var, font=("Courier", 24), wraplength=900, justify="center")
        self.mask_label.pack(pady=10)

        # Drawing area (matplotlib)
        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(side="left", padx=10)

        self.fig = Figure(figsize=(4,6))
        self.ax = self.fig.add_subplot(111)
        self.ax.axis("off")
        self.canvas = FigureCanvasTkAgg(self.fig, master=canvas_frame)
        self.canvas.get_tk_widget().pack()

        # Buttons and letters area
        right_frame = tk.Frame(self.root)
        right_frame.pack(side="right", fill="y", padx=10)

        info_frame = tk.Frame(right_frame)
        info_frame.pack(pady=6)
        self.guess_label_var = tk.StringVar()
        tk.Label(info_frame, text="Guessed Letters:", font=("Arial", 12, "bold")).pack(anchor="w")
        tk.Label(info_frame, textvariable=self.guess_label_var, font=("Arial", 12)).pack(anchor="w")

        self.attempts_var = tk.StringVar()
        tk.Label(info_frame, textvariable=self.attempts_var, font=("Arial", 12, "bold")).pack(anchor="w", pady=4)

        # Letter buttons (English only, larger size)
        letters_frame = tk.LabelFrame(right_frame, text="Choose a letter", padx=5, pady=5)
        letters_frame.pack(pady=6)

        english_letters = list("abcdefghijklmnopqrstuvwxyz")

        row = 0
        col = 0
        for ch in english_letters:
            b = tk.Button(letters_frame, text=ch.upper(), width=5, height=2, font=("Arial", 14), command=lambda c=ch: self.on_guess(c))
            b.grid(row=row, column=col, padx=3, pady=3)
            col += 1
            if col >= 7:
                col = 0
                row += 1

        # Control buttons
        control_frame = tk.Frame(right_frame)
        control_frame.pack(pady=10)
        tk.Button(control_frame, text="Restart", command=self.new_game, width=12, font=("Arial", 12)).pack(pady=4)
        tk.Button(control_frame, text="Exit", command=self.root.quit, width=12, font=("Arial", 12)).pack(pady=4)

    def new_game(self):
        self.setup_game_variables()
        self.update_mask()
        self.update_info()
        self.draw_hangman(0)

    def update_mask(self):
        display = ""
        for ch in self.secret:
            if ch == " ":
                display += "  "
            elif ch in self.guessed:
                display += ch + " "
            else:
                display += "_ "
        self.mask_var.set(display.strip())

    def update_info(self):
        self.guess_label_var.set(", ".join(self.all_guesses).upper())
        self.attempts_var.set(f"Mistakes: {self.wrong_attempts} / {self.max_attempts}")

    def on_guess(self, ch):
        ch = ch.lower()
        if ch in self.all_guesses:
            messagebox.showinfo("Info", "You have already tried this letter.")
            return

        self.all_guesses.append(ch)
        if ch in self.secret:
            self.guessed.add(ch)
        else:
            self.wrong_attempts += 1

        self.update_mask()
        self.update_info()
        self.draw_hangman(self.wrong_attempts)

        # Check win/lose state
        if all((c == " " or c in self.guessed) for c in self.secret):
            messagebox.showinfo("Congratulations!", f" You won!\nSentence: {self.secret}")
            self.draw_hangman(self.wrong_attempts)
        elif self.wrong_attempts >= self.max_attempts:
            messagebox.showinfo("Game Over", f"💀 No more attempts. The sentence was:\n{self.secret}")
            self.draw_hangman(self.max_attempts)

    def draw_hangman(self, stage):
        ax = self.ax
        ax.clear()
        ax.axis("off")
        # Draw the gallows
        ax.plot([0, 0], [0, 6], linewidth=6, color="saddlebrown")    # pole
        ax.plot([0, 3], [6, 6], linewidth=6, color="saddlebrown")    # beam
        ax.plot([3, 3], [6, 5.3], linewidth=4, color="saddlebrown")  # rope

        # Draw body parts (stage 0 to 6)
        if stage >= 1:
            head = matplotlib.patches.Circle((3, 4.6), 0.3, fill=False, linewidth=2)
            ax.add_patch(head)

        if stage >= 2:
            ax.plot([3, 3], [4.3, 3.0], linewidth=2, color="black")

        if stage >= 3:
            ax.plot([3, 2.5], [4.0, 3.3], linewidth=2, color="black")

        if stage >= 4:
            ax.plot([3, 3.5], [4.0, 3.3], linewidth=2, color="black")
            
        if stage >= 5:
            ax.plot([3, 2.6], [3.0, 2.0], linewidth=2, color="black")
        
        if stage >= 6:
            ax.plot([3, 3.4], [3.0, 2.0], linewidth=2, color="black")

        ax.set_xlim(-1, 5)
        ax.set_ylim(0, 7)
        ax.set_aspect('equal')
        self.canvas.draw()

# ---------------------------
# Start the application
# ---------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = HangmanGUI(root)
    root.mainloop()