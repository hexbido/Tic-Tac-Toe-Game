import customtkinter as ctk
import random

# --------------------------------[ Main Application ]-----------------------------------

class TicTacToeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Settings ---
        self.title("Tic Tac Toe - XO Project")
        self.geometry("500x600")
        
        # --- Game State Variables ---
        self.score_player = 0
        self.score_pc = 0
        self.game_over = False
        self.turn = "X"
        self.processing_turn = False # Flag to lock input during AI turn
        
        self.board = [""] * 9
        self.buttons = []

        # --- UI Layout Construction ---
        
        # 1. Score Board
        score_frame = ctk.CTkFrame(self, fg_color="transparent")
        score_frame.pack(pady=(20, 0))

        self.player_label = ctk.CTkLabel(score_frame, text="Player : 0", font=("Arial", 24, "bold"))
        self.player_label.pack(side="left", padx=30)

        self.pc_label = ctk.CTkLabel(score_frame, text="PC : 0", font=("Arial", 24, "bold"))
        self.pc_label.pack(side="left", padx=30)

        # 2. Result Display
        self.result_label = ctk.CTkLabel(self, text="Result = ...", font=("Arial", 20, "bold"), text_color="#FFD700")
        self.result_label.pack(pady=10)

        # 3. Controls
        self.restart_button = ctk.CTkButton(self, text="Restart Game", font=("Arial", 16, "bold"), 
                                            width=140, height=50, command=self.restart_game)
        self.restart_button.pack(pady=15)

        # 4. Game Grid
        self.create_ui()

    # --------------------------------[ UI Generation ]-----------------------------------

    def create_ui(self):
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(pady=10)

        for i in range(9):
            button = ctk.CTkButton(self.grid_frame, text="", font=("Arial", 40, "bold"), 
                                   width=120, height=120, fg_color="white",
                                   text_color="black", hover_color="#eeeeee",
                                   border_width=2, border_color="#ccc",
                                   command=lambda index=i: self.on_button_click(index))
            
            row_num = i // 3
            col_num = i % 3
            
            button.grid(row=row_num, column=col_num, padx=5, pady=5)
            self.buttons.append(button)

    def highlight_win(self, win_indices):
        success_color = "#2ecc71"
        for index in win_indices:
            self.buttons[index].configure(fg_color=success_color, hover_color=success_color)

    def highlight_tie(self):
        tie_color = "#e74c3c"
        for btn in self.buttons:
            btn.configure(fg_color=tie_color, hover_color=tie_color, text_color="white")

    # --------------------------------[ Game Logic ]-----------------------------------

    def on_button_click(self, index):
        # Prevent move if game over, spot taken, or PC is thinking
        if self.game_over or self.board[index] != "" or self.processing_turn: 
            return
        
        # --- Player Move ---
        self.board[index] = "X"
        button_clicked = self.buttons[index]
        button_clicked.configure(text="X", fg_color="#ffecec")
        
        # Check win condition
        if self.check_winner("X"):
            return

        # Lock input and schedule PC move
        self.processing_turn = True
        self.after(500, self.computer_turn)

    def computer_turn(self):
        if self.game_over:
            self.processing_turn = False
            return

        # Find empty spots
        empty_spots = []
        for index in range(9):
            if self.board[index] == "":
                empty_spots.append(index)

        # Make a move (Random Logic)
        if empty_spots:
            choice = random.choice(empty_spots)
            self.board[choice] = "O"

            button_clicked = self.buttons[choice]
            button_clicked.configure(text="O", fg_color="#e0f7fa")
            
            self.check_winner("O")
        
        # Unlock input after PC move
        self.processing_turn = False 

    def check_winner(self, player_symbol):
        winning_combinations = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8), # Rows
            (0, 3, 6), (1, 4, 7), (2, 5, 8), # Columns
            (0, 4, 8), (2, 4, 6)             # Diagonals
        ]

        for a, b, c in winning_combinations:
            if self.board[a] == self.board[b] == self.board[c] == player_symbol:
                self.game_over = True
                self.result_label.configure(text=f"Result: {player_symbol} Wins!", 
                                            text_color="#2ecc71" if player_symbol == "X" else "#e74c3c")
                self.highlight_win([a, b, c])
                
                if player_symbol == "X":
                    self.score_player += 1
                    self.player_label.configure(text=f"Player : {self.score_player}")
                else:
                    self.score_pc += 1
                    self.pc_label.configure(text=f"PC : {self.score_pc}")
                
                return True

        if "" not in self.board:
            self.game_over = True
            self.result_label.configure(text="Result: Tie!", text_color="white")
            self.highlight_tie()
            return True

        return False

    def restart_game(self):
        self.game_over = False
        self.processing_turn = False # Reset lock
        self.board = [""] * 9
        self.result_label.configure(text="Result = ...", text_color="#FFD700")
        
        for button in self.buttons:
            button.configure(text="", fg_color="white", text_color="black")

# --------------------------------[ Execution ]-----------------------------------

if __name__ == "__main__":
    TicTacToeApp().mainloop()