import customtkinter as ctk
import random
import os
import winsound
import threading 
import json

# --------------------------------[ Configuration & Constants ]-----------------------------------

# --- Color Configuration ---
COLOR_BG = ("#f0f2f5", "#1a1a1a")       
COLOR_SIDEBAR = ("#ffffff", "#151515")  
COLOR_BTN_DEFAULT = ("#ffffff", "#333333") 
COLOR_BTN_HOVER = ("#e6e6e6", "#444444")
COLOR_TEXT_HEADER = ("#1a1a1a", "#FFFFFF")
COLOR_TEXT_SUB = ("#555555", "#aaaaaa")

# --- Gameplay Palette ---
COLOR_X_BG = "#d6eaf8" 
COLOR_O_BG = "#fadbd8" 
COLOR_WIN  = "#2ecc71" 
COLOR_TIE  = "#e74c3c" 
COLOR_ACCENT = ("#007acc", "#00E5FF") 
COLOR_ENEMY = ("#d32f2f", "#FF2E63")

# --------------------------------[ Main Application Class ]-----------------------------------

class TicTacToeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Setup ---
        self.title("XO Battle Arena - Bido Edition")
        self.geometry("800x600")
        self.minsize(800, 600)
        self.resizable(True, True) 
        
        # --- Game State ---
        self.player_name = "Hero"
        self.opponent_name = "AI Terminator"
        self.score_player = 0
        self.score_opponent = 0
        self.difficulty = "Hard" 
        self.theme_mode = "Dark"
        
        # --- Logic Control ---
        self.game_mode = "PvE"
        self.turn = "X"
        self.game_over = False
        self.board = [""] * 9
        self.moves_stack = []
        self.processing_turn = False 
        
        # --- Initialization ---
        self.load_data()
        ctk.set_appearance_mode(self.theme_mode)

        # --- Grid Layout ---
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.current_frame = None

        # --- Input Binding ---
        self.bind("<Key>", self.on_key_press)

        # --- Launch App ---
        self.show_start_screen()

    # --------------------------------[ View: Lobby Screen ]-----------------------------------

    def show_start_screen(self):
        # Render main menu configuration
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = ctk.CTkFrame(self, fg_color=COLOR_BG)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        
        # Layout weights
        self.current_frame.grid_columnconfigure(0, weight=1)
        self.current_frame.grid_rowconfigure(0, weight=1) 
        self.current_frame.grid_rowconfigure(4, weight=1) 

        center_frame = ctk.CTkFrame(self.current_frame, fg_color="transparent")
        center_frame.grid(row=1, column=0)

        # Theme Switch
        theme_btn = ctk.CTkSwitch(self.current_frame, text="Dark Mode", command=self.change_theme, 
                                  text_color=COLOR_TEXT_HEADER)
        if self.theme_mode == "Dark": theme_btn.select()
        else: theme_btn.deselect(); theme_btn.configure(text="Light Mode")
        theme_btn.place(relx=0.95, rely=0.05, anchor="ne")

        # Header
        ctk.CTkLabel(center_frame, text="X-O Battle Arena", font=("Segoe UI", 48, "bold"), 
                     text_color=COLOR_ACCENT).pack(pady=(10, 5))
        
        ctk.CTkLabel(center_frame, text="Play & Go", font=("Segoe UI", 24, "bold"), 
                     text_color=COLOR_TEXT_HEADER).pack(pady=(0, 40))

        # Inputs
        input_container = ctk.CTkFrame(center_frame, fg_color="transparent")
        input_container.pack(pady=10)

        # 1. Name
        ctk.CTkLabel(input_container, text="Enter Your Name:", font=("Arial", 14, "bold"), text_color=COLOR_TEXT_SUB).pack(pady=(10, 5))
        self.name_entry = ctk.CTkEntry(input_container, placeholder_text="Hero Name...", width=300, height=40, font=("Arial", 16))
        self.name_entry.pack(pady=5)
        if self.player_name != "Hero": self.name_entry.insert(0, self.player_name)

        # 2. Mode
        ctk.CTkLabel(input_container, text="Select Mode:", font=("Arial", 14, "bold"), text_color=COLOR_TEXT_SUB).pack(pady=(20, 5))
        self.mode_seg = ctk.CTkSegmentedButton(input_container, values=["Vs Computer", "Vs Friend"], 
                                               command=self.toggle_mode_options,
                                               width=300, height=35, selected_color=COLOR_ACCENT)
        self.mode_seg.set("Vs Computer")
        self.mode_seg.pack(pady=5)

        # 3. Dynamic Options
        self.diff_frame = ctk.CTkFrame(input_container, fg_color="transparent")
        self.diff_frame.pack(pady=10)
        
        ctk.CTkLabel(self.diff_frame, text="AI Difficulty:", font=("Arial", 14, "bold"), text_color="#f1c40f").pack(pady=(5, 5))
        self.diff_seg = ctk.CTkSegmentedButton(self.diff_frame, values=["Easy", "Medium", "Hard"], 
                                               width=300, selected_color="#f1c40f", selected_hover_color="#f39c12", text_color="black")
        self.diff_seg.set(self.difficulty)
        self.diff_seg.pack()

        self.friend_entry = ctk.CTkEntry(input_container, placeholder_text="Friend's Name...", width=300, height=40, font=("Arial", 16))

        # Start Button
        start_btn = ctk.CTkButton(center_frame, text="Start Battle 🚀", font=("Arial", 18, "bold"), 
                                  height=55, width=260, fg_color=COLOR_ENEMY, hover_color="#C2185B",
                                  command=self.start_game)
        start_btn.pack(pady=50)

    def toggle_mode_options(self, value):
        # Switch between Difficulty and Friend Name
        self.play_sound("click")
        if value == "Vs Friend":
            self.diff_frame.pack_forget()
            self.friend_entry.pack(pady=10, after=self.mode_seg)
        else:
            self.friend_entry.pack_forget()
            self.diff_frame.pack(pady=10, after=self.mode_seg)

    def start_game(self):
        # Initialize Game
        self.play_sound("click")
        p_name = self.name_entry.get()
        self.player_name = p_name if p_name else "Hero"
        
        mode = self.mode_seg.get()
        if mode == "Vs Computer":
            self.game_mode = "PvE"
            self.opponent_name = "AI Terminator"
            self.difficulty = self.diff_seg.get()
        else:
            self.game_mode = "PvP"
            f_name = self.friend_entry.get()
            self.opponent_name = f_name if f_name else "Player 2"
        
        self.board = [""] * 9
        self.moves_stack = []
        self.turn = "X"
        self.game_over = False
        self.processing_turn = False 
        self.show_game_screen()

    # --------------------------------[ View: Game Arena ]-----------------------------------

    def show_game_screen(self):
        # Render Gameplay Interface
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = ctk.CTkFrame(self, fg_color=COLOR_BG)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        
        # --- Sidebar ---
        sidebar = ctk.CTkFrame(self.current_frame, width=240, corner_radius=0, fg_color=COLOR_SIDEBAR)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False) 
        
        ctk.CTkLabel(sidebar, text="Controls", font=("Arial", 18, "bold"), text_color=COLOR_TEXT_SUB).pack(pady=(40, 30))
        
        # Tools
        ctk.CTkButton(sidebar, text="Get Hint 💡", command=self.show_hint, fg_color="#FBC02D", text_color="black", hover_color="#F9A825", height=45).pack(pady=10, padx=25, fill="x")
        ctk.CTkButton(sidebar, text="Undo Move ↩️", command=self.undo_move, fg_color="#607D8B", hover_color="#455A64", height=45).pack(pady=10, padx=25, fill="x")
        ctk.CTkButton(sidebar, text="Reset Board 🔄", command=self.restart_round, fg_color="#009688", hover_color="#00796B", height=45).pack(pady=10, padx=25, fill="x")
        
        # Divider
        ctk.CTkFrame(sidebar, height=2, fg_color=COLOR_TEXT_SUB).pack(pady=30, fill="x", padx=15)
        
        # Navigation
        ctk.CTkButton(sidebar, text="Main Menu 🏠", command=self.show_start_screen, 
                      fg_color="transparent", border_width=2, border_color=COLOR_TEXT_SUB, text_color=COLOR_TEXT_HEADER, height=45).pack(pady=10, padx=25, fill="x")
        
        ctk.CTkButton(sidebar, text="Reset Score 🗑️", command=self.reset_scores, 
                      fg_color="#C62828", hover_color="#B71C1C", height=45).pack(pady=10, padx=25, fill="x")

        # --- Main Area ---
        main_area = ctk.CTkFrame(self.current_frame, fg_color="transparent")
        main_area.pack(side="right", expand=True, fill="both", padx=30, pady=30)

        # 1. Scoreboard
        score_frame = ctk.CTkFrame(main_area, fg_color="transparent")
        score_frame.pack(fill="x", pady=(0, 20))
        
        # P1
        self.p1_label = ctk.CTkLabel(score_frame, text=f"{self.player_name}\n{self.score_player}", 
                                     font=("Segoe UI", 26, "bold"), text_color=COLOR_ACCENT, justify="center")
        self.p1_label.pack(side="left", expand=True)
        
        ctk.CTkLabel(score_frame, text="VS", font=("Segoe UI", 22, "bold"), 
                     text_color=COLOR_TEXT_SUB).pack(side="left", padx=20)
        
        # P2
        if self.game_mode == "PvE":
            opp_text = f"{self.opponent_name} ({self.difficulty})\n{self.score_opponent}"
        else:
            opp_text = f"{self.opponent_name}\n{self.score_opponent}"

        self.p2_label = ctk.CTkLabel(score_frame, text=opp_text, 
                                     font=("Segoe UI", 26, "bold"), text_color=COLOR_ENEMY, justify="center")
        self.p2_label.pack(side="left", expand=True)

        # 2. Status
        self.status_label = ctk.CTkLabel(main_area, text=f"Turn: {self.player_name} (X)", font=("Arial", 20, "bold"), text_color=COLOR_TEXT_HEADER)
        self.status_label.pack(pady=(0, 15))
        
        # 3. Grid
        self.grid_frame = ctk.CTkFrame(main_area, fg_color="transparent")
        self.grid_frame.pack(expand=True) 
        
        self.buttons = []
        for i in range(9):
            btn = ctk.CTkButton(self.grid_frame, text="", font=("Arial", 42, "bold"), 
                                width=110, height=110, 
                                fg_color=COLOR_BTN_DEFAULT, hover_color=COLOR_BTN_HOVER, 
                                border_width=2, border_color="#aaa", corner_radius=15, text_color="black",
                                command=lambda index=i: self.on_button_click(index))
            
            r, c = divmod(i, 3)
            btn.grid(row=r, column=c, padx=8, pady=8)
            self.buttons.append(btn)

        # 4. Chat
        self.chat_label = ctk.CTkLabel(main_area, text='AI: "Target acquired..."', font=("Consolas", 14, "italic"), text_color=COLOR_TEXT_SUB)
        self.chat_label.pack(pady=(20, 0))

    # --------------------------------[ Controller: Game Logic ]-----------------------------------

    def on_button_click(self, index):
        # Prevent input if locked or invalid
        if not hasattr(self, 'buttons') or self.game_over or self.board[index] != "" or self.processing_turn: 
            return
        
        if self.game_mode == "PvE":
            self.processing_turn = True

        self.play_sound("click")
        
        current_symbol = self.turn
        self.make_move(index, current_symbol)
        self.moves_stack.append(index)

        if self.check_winner(current_symbol): 
            self.processing_turn = False 
            return

        if self.game_mode == "PvP":
            self.turn = "O" if self.turn == "X" else "X"
            current_name = self.player_name if self.turn == "X" else self.opponent_name
            self.status_label.configure(text=f"Turn: {current_name} ({self.turn})")
            self.update_chat("pvp")
            self.processing_turn = False 
        else:
            self.turn = "O"
            self.status_label.configure(text=f"{self.opponent_name} is thinking...", text_color=COLOR_ENEMY)
            self.update_chat("thinking")
            delay = 400 if self.difficulty == "Easy" else 700
            self.after(delay, self.computer_turn)

    def computer_turn(self):
        # AI Logic
        if self.game_over: 
            self.processing_turn = False
            return
            
        move = None
        empty_spots = [i for i, x in enumerate(self.board) if x == ""]
        if not empty_spots: 
            self.processing_turn = False
            return

        if self.difficulty == "Easy":
            move = random.choice(empty_spots)
        elif self.difficulty == "Medium":
            if random.random() < 0.3: move = random.choice(empty_spots)
            else:
                move = self.get_best_move()
                if move is None: move = random.choice(empty_spots)
        else: # Hard
            move = self.get_best_move()

        if move is not None:
            self.make_move(move, "O")
            self.moves_stack.append(move)
            self.play_sound("click")
            
            if not self.check_winner("O"):
                self.turn = "X"
                self.status_label.configure(text=f"Turn: {self.player_name} (X)", text_color=COLOR_TEXT_HEADER)
                self.update_chat("player_turn")
        
        self.processing_turn = False

    def make_move(self, index, symbol):
        # Update UI
        self.board[index] = symbol
        self.buttons[index].configure(text=symbol)
        
        if symbol == "X":
            self.buttons[index].configure(fg_color=COLOR_X_BG, text_color="black", border_color="#3498db")
        else:
            self.buttons[index].configure(fg_color=COLOR_O_BG, text_color="black", border_color="#e74c3c")

    def check_winner(self, player_symbol):
        # Check Win/Tie
        winning_combinations = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
        for a, b, c in winning_combinations:
            if self.board[a] == self.board[b] == self.board[c] == player_symbol:
                self.game_over = True
                
                win_color = COLOR_WIN 
                winner_name = self.player_name if player_symbol == "X" else self.opponent_name
                
                self.status_label.configure(text=f"{winner_name} Wins! 🎉", text_color=win_color)
                
                if player_symbol == "X": 
                    self.score_player += 1
                    self.update_chat("lose") 
                    self.highlight_win([a,b,c], win_color, sound="win") 
                else: 
                    self.score_opponent += 1
                    self.update_chat("win") 
                    self.highlight_win([a,b,c], win_color, sound="lose")

                self.update_scores_ui()
                self.save_data()
                return True

        if "" not in self.board:
            self.game_over = True
            self.status_label.configure(text="It's a Tie!", text_color=COLOR_TIE)
            self.update_chat("draw")
            
            for btn in self.buttons: 
                btn.configure(fg_color=COLOR_TIE, text_color="white", border_color="#fff") 
            self.play_sound("tie")
            return True
        return False

    def highlight_win(self, indices, color, sound):
        # Highlight winner
        self.play_sound(sound) 
        for i in indices:
            self.buttons[i].configure(fg_color=color, text_color="white", border_color="#FFF", border_width=3)

    # --------------------------------[ AI Engine (Minimax) ]-----------------------------------

    def get_best_move(self):
        # Smart Move Calculation
        best_score = -float('inf')
        move = None
        for i in range(9):
            if self.board[i] == "":
                self.board[i] = "O"
                score = self.minimax(self.board, 0, False)
                self.board[i] = ""
                if score > best_score:
                    best_score = score
                    move = i
        return move

    def minimax(self, board, depth, is_maximizing):
        wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
        for a,b,c in wins:
            if board[a] == board[b] == board[c] and board[a] != "":
                return 10 if board[a] == "O" else -10
        if "" not in board: return 0

        if is_maximizing:
            best_score = -float('inf')
            for i in range(9):
                if board[i] == "":
                    board[i] = "O"
                    score = self.minimax(board, depth + 1, False)
                    board[i] = ""
                    best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for i in range(9):
                if board[i] == "":
                    board[i] = "X"
                    score = self.minimax(board, depth + 1, True)
                    board[i] = ""
                    best_score = min(score, best_score)
            return best_score

    # --------------------------------[ Tools & Utilities ]-----------------------------------

    def undo_move(self):
        # Undo functionality
        if not self.moves_stack or self.game_over or self.processing_turn: return
        self.play_sound("click")
        
        steps = 2 if self.game_mode == "PvE" else 1
        for _ in range(steps):
            if self.moves_stack:
                idx = self.moves_stack.pop()
                self.board[idx] = ""
                self.buttons[idx].configure(text="", fg_color=COLOR_BTN_DEFAULT, border_color="#aaa")
        
        self.turn = "X" if self.game_mode == "PvE" else ("O" if self.turn == "X" else "X")
        current_name = self.player_name if self.turn == "X" else self.opponent_name
        self.status_label.configure(text=f"Turn: {current_name} ({self.turn})")
        self.game_over = False

    def show_hint(self):
        # Smart Hint
        if self.game_over or self.processing_turn: return
        self.play_sound("click")
        
        best_score = float('inf') 
        best_move = None
        
        for i in range(9):
            if self.board[i] == "":
                self.board[i] = "X"
                score = self.minimax(self.board, 0, True) 
                self.board[i] = ""
                if score < best_score:
                    best_score = score
                    best_move = i
        
        if best_move is None:
             empty = [i for i,x in enumerate(self.board) if x == ""]
             if 4 in empty: best_move = 4 
             elif empty: best_move = random.choice(empty)

        if best_move is not None:
             self.buttons[best_move].configure(border_color="#FFD700", border_width=4)

    # --------------------------------[ System & Data Management ]-----------------------------------

    def restart_round(self):
        if self.processing_turn: return 
        self.play_sound("click")
        self.board = [""] * 9
        self.moves_stack = []
        self.turn = "X"
        self.game_over = False
        self.processing_turn = False
        self.status_label.configure(text=f"Turn: {self.player_name} (X)", text_color=COLOR_TEXT_HEADER)
        for btn in self.buttons:
            btn.configure(text="", fg_color=COLOR_BTN_DEFAULT, border_color="#aaa", border_width=2)

    def reset_scores(self):
        self.play_sound("click")
        self.score_player = 0
        self.score_opponent = 0
        self.update_scores_ui()
        self.save_data()
        self.restart_round()

    def update_scores_ui(self):
        self.p1_label.configure(text=f"{self.player_name}\n{self.score_player}")
        # Added score display for opponent in PvE mode
        if self.game_mode == "PvE":
            opp_text = f"{self.opponent_name} ({self.difficulty})\n{self.score_opponent}"
        else:
            opp_text = f"{self.opponent_name}\n{self.score_opponent}"
        self.p2_label.configure(text=opp_text)

    def update_chat(self, context):
        comments = {
            "thinking": ["Analyzing...", "Calculating...", "Optimizing..."],
            "player_turn": ["Your move.", "Waiting...", "Focus!"],
            "win": ["Dominance.", "Victory!", "Easy."],
            "lose": ["System Error.", "Unlucky.", "Recalculating."],
            "draw": ["Equilibrium.", "Tie.", "Balanced."],
            "pvp": ["Nice move!", "Defend!", "Focus!"]
        }
        if self.game_mode == "PvE" or context == "pvp":
            msg = random.choice(comments.get(context, ["..."]))
            self.chat_label.configure(text=f'AI: "{msg}"')

    def on_key_press(self, event):
        if self.current_frame and hasattr(self, 'buttons') and event.char in "123456789":
            self.on_button_click(int(event.char)-1)

    def change_theme(self):
        self.play_sound("click")
        if self.theme_mode == "Dark":
            self.theme_mode = "Light"
            ctk.set_appearance_mode("Light")
        else:
            self.theme_mode = "Dark"
            ctk.set_appearance_mode("Dark")
        self.save_data()
        
        if hasattr(self, 'name_entry'): 
            self.show_start_screen()
        elif hasattr(self, 'buttons'): 
            self.show_game_screen()
            for i, symbol in enumerate(self.board):
                if symbol != "":
                    self.make_move(i, symbol)

    # --- HYBRID AUDIO SYSTEM ---
    def play_sound(self, sound_type):
        # Tries file first, fallback to synth
        def run():
            # 1. Try file
            try:
                current_dir = os.path.dirname(os.path.abspath(__file__))
                sound_path = os.path.join(current_dir, f"{sound_type}.wav")
                
                if os.path.exists(sound_path) and os.path.getsize(sound_path) > 1000:
                    winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                    return 
            except: pass

            # 2. Fallback Synth
            try:
                if sound_type == "click":
                    winsound.Beep(1000, 30) 
                elif sound_type == "win":
                    winsound.Beep(523, 100); winsound.Beep(659, 100); winsound.Beep(784, 100); winsound.Beep(1046, 200)
                elif sound_type == "lose":
                    winsound.Beep(392, 150); winsound.Beep(370, 150); winsound.Beep(349, 150); winsound.Beep(330, 400)
                elif sound_type == "tie":
                    winsound.Beep(200, 150); winsound.Beep(150, 300)
            except: pass
            
        threading.Thread(target=run, daemon=True).start()

    def save_data(self):
        data = {"p": self.score_player, "o": self.score_opponent, "theme": self.theme_mode}
        try:
            with open("xo_bido_data.json", "w") as f: json.dump(data, f)
        except: pass

    def load_data(self):
        try:
            if os.path.exists("xo_bido_data.json"):
                with open("xo_bido_data.json", "r") as f:
                    data = json.load(f)
                    self.score_player = data.get("p", 0)
                    self.score_opponent = data.get("o", 0)
                    self.theme_mode = data.get("theme", "Dark")
        except: pass

# --------------------------------[ Application Entry Point ]-----------------------------------

if __name__ == "__main__":
    app = TicTacToeApp()
    app.mainloop()