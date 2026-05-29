import tkinter as tk
from tkinter import messagebox

# ============================================================
# Calculator Application
# ============================================================
# A modern calculator with dark/light mode, keyboard support,
# calculation history, hover effects, and button animations.
# ============================================================


class Calculator:
    """Main calculator class that handles all logic and UI."""

    def __init__(self):
        """Initialize the calculator window, variables, and UI."""
        self.root = tk.Tk()
        self.root.title("Calculator")
        self.root.resizable(False, False)

        # --- Color Themes ---
        self.themes = {
            "dark": {
                "bg": "#1a1a2e",
                "fg": "#ffffff",
                "display_bg": "#16213e",
                "display_fg": "#ffffff",
                "history_fg": "#6c6c8a",
                "btn_num": ("#2d2d44", "#ffffff"),
                "btn_num_hover": ("#3d3d5c", "#ffffff"),
                "btn_op": ("#0f3460", "#ffffff"),
                "btn_op_hover": ("#1a5276", "#ffffff"),
                "btn_eq": ("#e94560", "#ffffff"),
                "btn_eq_hover": ("#ff6b81", "#ffffff"),
                "btn_fn": ("#4a4a6a", "#a0a0c0"),
                "btn_fn_hover": ("#5a5a7a", "#c0c0e0"),
                "toggle_text": "\u2600",  # sun icon for light mode
            },
            "light": {
                "bg": "#f0f0f5",
                "fg": "#1a1a2e",
                "display_bg": "#ffffff",
                "display_fg": "#1a1a2e",
                "history_fg": "#888899",
                "btn_num": ("#ffffff", "#1a1a2e"),
                "btn_num_hover": ("#e8e8f0", "#1a1a2e"),
                "btn_op": ("#d4e6f1", "#0f3460"),
                "btn_op_hover": ("#a9cce3", "#0f3460"),
                "btn_eq": ("#e94560", "#ffffff"),
                "btn_eq_hover": ("#ff6b81", "#ffffff"),
                "btn_fn": ("#e0e0ea", "#4a4a6a"),
                "btn_fn_hover": ("#d0d0da", "#4a4a6a"),
                "toggle_text": "\u263e",  # moon icon for dark mode
            },
        }
        self.current_theme = "dark"

        # --- Calculator State ---
        self.expression = ""
        self.display_var = tk.StringVar(value="0")
        self.history_var = tk.StringVar(value="")

        # Center the window on screen
        self.window_width = 360
        self.window_height = 540
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - self.window_width) // 2
        y = (screen_h - self.window_height) // 2
        self.root.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")

        self.build_ui()
        self.apply_theme("dark")
        self.bind_keyboard()
        self.root.mainloop()

    # ============================================================
    # UI BUILDING
    # ============================================================

    def build_ui(self):
        """Create all UI widgets: display area, history, and buttons."""
        # --- Display Area ---
        self.display_frame = tk.Frame(self.root)
        self.display_frame.pack(fill="x", padx=15, pady=(25, 5))

        # History label (shows previous calculation)
        self.history_label = tk.Label(
            self.display_frame,
            textvariable=self.history_var,
            font=("Segoe UI", 10),
            anchor="e",
            height=1,
        )
        self.history_label.pack(fill="x")

        # Main display entry
        self.display_entry = tk.Entry(
            self.display_frame,
            textvariable=self.display_var,
            font=("Segoe UI", 32, "bold"),
            bd=0,
            justify="right",
            state="readonly",
            readonlybackground="#16213e",
        )
        self.display_entry.pack(fill="x", pady=(0, 15))

        # --- Mode Toggle Button ---
        self.toggle_btn = tk.Button(
            self.root,
            text="\u2600",
            font=("Segoe UI", 12),
            bd=0,
            cursor="hand2",
            command=self.toggle_theme,
        )
        self.toggle_btn.pack(anchor="ne", padx=20, pady=(0, 5))

        # --- Button Grid ---
        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.pack(padx=15, pady=(0, 20), fill="both", expand=True)

        # Configure grid rows and columns to resize evenly
        for i in range(5):
            self.btn_frame.grid_rowconfigure(i, weight=1, minsize=60)
        for i in range(4):
            self.btn_frame.grid_columnconfigure(i, weight=1, minsize=60)

        # Button layout: (text, row, col, colspan, type)
        buttons = [
            # Row 0: Functions
            ("C", 0, 0, 1, "fn"),
            ("\u232b", 0, 1, 1, "fn"),  # backspace
            ("%", 0, 2, 1, "fn"),
            ("\u00f7", 0, 3, 1, "op"),  # division sign
            # Row 1
            ("7", 1, 0, 1, "num"),
            ("8", 1, 1, 1, "num"),
            ("9", 1, 2, 1, "num"),
            ("\u00d7", 1, 3, 1, "op"),  # multiplication sign
            # Row 2
            ("4", 2, 0, 1, "num"),
            ("5", 2, 1, 1, "num"),
            ("6", 2, 2, 1, "num"),
            ("-", 2, 3, 1, "op"),
            # Row 3
            ("1", 3, 0, 1, "num"),
            ("2", 3, 1, 1, "num"),
            ("3", 3, 2, 1, "num"),
            ("+", 3, 3, 1, "op"),
            # Row 4
            ("0", 4, 0, 2, "num"),
            (".", 4, 2, 1, "num"),
            ("=", 4, 3, 1, "eq"),
        ]

        # Store button references for theme updates
        self.buttons = []

        for text, row, col, span, btn_type in buttons:
            btn = self.create_button(text, row, col, span, btn_type)
            self.buttons.append(btn)

    def create_button(self, text, row, col, span, btn_type):
        """Create a single button with proper styling and event bindings."""
        bg, fg = "#2d2d44", "#ffffff"  # temporary, will be themed

        # Determine command based on button type
        if text == "C":
            cmd = self.clear_all
        elif text == "\u232b":
            cmd = self.backspace
        elif text == "=":
            cmd = self.calculate
        elif text == "\u00d7":
            cmd = lambda: self.append("*")
        elif text == "\u00f7":
            cmd = lambda: self.append("/")
        elif text == "%":
            cmd = self.percent
        else:
            cmd = lambda t=text: self.append(t)

        btn = tk.Button(
            self.btn_frame,
            text=text,
            font=("Segoe UI", 16, "bold"),
            bd=0,
            cursor="hand2",
            command=cmd,
        )
        btn.grid(row=row, column=col, columnspan=span, padx=3, pady=3, sticky="nsew")

        # Store button type for hover/theme changes
        btn.btn_type = btn_type
        btn._original_text = text

        # Bind hover events
        btn.bind("<Enter>", lambda e, b=btn: self.on_hover_in(b))
        btn.bind("<Leave>", lambda e, b=btn: self.on_hover_out(b))
        # Bind press/release for click animation
        btn.bind("<ButtonPress-1>", lambda e, b=btn: self.on_press(b))
        btn.bind("<ButtonRelease-1>", lambda e, b=btn: self.on_release(b))

        return btn

    # ============================================================
    # THEME MANAGEMENT
    # ============================================================

    def apply_theme(self, theme_name):
        """Apply the chosen theme (dark or light) to all widgets."""
        theme = self.themes[theme_name]
        self.current_theme = theme_name

        self.root.configure(bg=theme["bg"])
        self.display_frame.configure(bg=theme["bg"])
        self.history_label.configure(bg=theme["bg"], fg=theme["history_fg"])
        self.display_entry.configure(
            bg=theme["display_bg"],
            fg=theme["display_fg"],
            readonlybackground=theme["display_bg"],
            insertbackground=theme["display_fg"],
        )
        self.btn_frame.configure(bg=theme["bg"])
        self.toggle_btn.configure(
            bg=theme["bg"],
            fg=theme["fg"],
            activebackground=theme["bg"],
            activeforeground=theme["fg"],
            text=theme["toggle_text"],
        )

        # Re-theme all buttons
        for btn in self.buttons:
            self.apply_button_theme(btn)

    def apply_button_theme(self, btn):
        """Apply the current theme colors to a single button."""
        theme = self.themes[self.current_theme]
        btn_type = btn.btn_type

        if btn_type == "num":
            bg, fg = theme["btn_num"]
        elif btn_type == "op":
            bg, fg = theme["btn_op"]
        elif btn_type == "eq":
            bg, fg = theme["btn_eq"]
        else:  # fn
            bg, fg = theme["btn_fn"]

        btn.configure(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

    def toggle_theme(self):
        """Switch between dark and light mode."""
        new = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme(new)

    # ============================================================
    # HOVER & ANIMATION EFFECTS
    # ============================================================

    def on_hover_in(self, btn):
        """Lighten button background on mouse enter."""
        theme = self.themes[self.current_theme]
        btn_type = btn.btn_type

        if btn_type == "num":
            _, hover = theme["btn_num"], theme["btn_num_hover"]
        elif btn_type == "op":
            _, hover = theme["btn_op"], theme["btn_op_hover"]
        elif btn_type == "eq":
            _, hover = theme["btn_eq"], theme["btn_eq_hover"]
        else:
            _, hover = theme["btn_fn"], theme["btn_fn_hover"]

        btn.configure(bg=hover[0], fg=hover[1])

    def on_hover_out(self, btn):
        """Restore original button background on mouse leave."""
        self.apply_button_theme(btn)

    def on_press(self, btn):
        """Shrink button slightly on click for animation effect."""
        btn.configure(pady=5)

    def on_release(self, btn):
        """Restore button size after release."""
        btn.configure(pady=3)

    # ============================================================
    # KEYBOARD SUPPORT
    # ============================================================

    def bind_keyboard(self):
        """Bind keyboard keys to calculator functions."""
        self.root.bind("<Key>", self.key_press)

    def key_press(self, event):
        """Handle keyboard input and map to calculator actions."""
        key = event.char
        if key.isdigit() or key == ".":
            self.append(key)
        elif key in "+-*/":
            # Map ÷ and × typed characters too
            self.append(key)
        elif key == "\r" or key == "\n":  # Enter key
            self.calculate()
        elif key == "\x08":  # Backspace
            self.backspace()
        elif key == "\x1b":  # Escape
            self.clear_all()
        elif key == "%":
            self.percent()

    # ============================================================
    # CALCULATOR LOGIC
    # ============================================================

    def append(self, value):
        """Append a character (digit, operator, decimal) to the expression."""
        # Prevent multiple consecutive operators
        if value in "+-*/" and self.expression and self.expression[-1] in "+-*/":
            self.expression = self.expression[:-1] + value
            self.display_var.set(self.expression)
            return

        # Prevent multiple decimal points in the same number
        if value == ".":
            # Find the last operator to determine current number
            last_op = max(
                self.expression.rfind(op) for op in "+-*/"
            )
            last_number = self.expression[last_op + 1:] if last_op != -1 else self.expression
            if "." in last_number:
                return

        self.expression += value
        self.display_var.set(self.expression)

    def clear_all(self):
        """Clear the entire expression and history."""
        self.expression = ""
        self.display_var.set("0")
        self.history_var.set("")

    def backspace(self):
        """Remove the last character from the expression."""
        self.expression = self.expression[:-1]
        self.display_var.set(self.expression if self.expression else "0")

    def percent(self):
        """Convert the current number to a percentage (divide by 100)."""
        try:
            value = float(self.expression) if self.expression else 0
            self.expression = str(value / 100)
            self.display_var.set(self.expression)
        except ValueError:
            self.show_error("Invalid input for percentage")

    def calculate(self):
        """Evaluate the current mathematical expression safely."""
        if not self.expression:
            return

        # Check if expression ends with an operator
        if self.expression[-1] in "+-*/":
            self.show_error("Incomplete expression")
            return

        try:
            # Save the expression for history
            history_text = self.expression

            # Evaluate using Python's eval with safety in mind
            # Only allow numbers and basic operators
            allowed_chars = set("0123456789+-*/.%()")
            if not all(c in allowed_chars for c in self.expression):
                self.show_error("Invalid characters")
                return

            result = eval(self.expression)

            # Handle floating point results
            if isinstance(result, float):
                # Display as int if it's a whole number
                if result == int(result):
                    result = int(result)
                else:
                    # Limit decimal places
                    result = round(result, 10)

            # Update history
            self.history_var.set(f"{history_text} =")

            # Store result as string for further calculations
            self.expression = str(result)
            self.display_var.set(self.expression)

        except ZeroDivisionError:
            self.show_error("Cannot divide by zero")
        except SyntaxError:
            self.show_error("Invalid expression")
        except Exception:
            self.show_error("Error")

    def show_error(self, message):
        """Display an error and reset the calculator."""
        self.display_var.set(message)
        self.expression = ""
        # Clear error after 1.5 seconds using a timer
        self.root.after(1500, lambda: self.display_var.set("0"))


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":
    Calculator()
