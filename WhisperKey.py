import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import ttk
import string  # Diffrent Language Add ki uske liye......(Hindi, etc..)

APP_ICON = "WhisperKey.ico"   # Title Bar wala Logo 
APP_LOGO = "WhisperKey.png"   # Loding Window Ka Logo 

splash_logo = None
app_logo = None


# ................ Encryption Mode Code ..................... 

def caesar_cipher(text: str, shift: int) -> str:
    result = ""
    for char in text:
        if char.isalpha():
            base = ord("A") if char.isupper() else ord("a")
            result += chr((ord(char) - base + shift) % 26 + base)
        else:
            result += char
    return result


def reverse_cipher(text: str) -> str:
    return text[::-1]


#........... Multilingual Atbash: English/European , Hindi , Cyrillic .................
def atbash_cipher(text: str) -> str:
    result = ""

    # Hindi 
    hindi_alphabet = [
        "अ", "आ", "इ", "ई", "उ", "ऊ", "ए", "ऐ", "ओ", "औ",
        "क", "ख", "ग", "घ", "ङ",
        "च", "छ", "ज", "झ", "ञ",
        "ट", "ठ", "ड", "ढ", "ण",
        "त", "थ", "द", "ध", "न",
        "प", "फ", "ब", "भ", "म",
        "य", "र", "ल", "व",
        "श", "ष", "स", "ह"
    ]
    hindi_reverse = list(reversed(hindi_alphabet))

    # Latin (English + most European languages)
    latin_lower = string.ascii_lowercase
    latin_upper = string.ascii_uppercase

    # Cyrillic (Russian etc.)
    cyrillic_upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    cyrillic_lower = cyrillic_upper.lower()
    cyrillic_rev_up = cyrillic_upper[::-1]
    cyrillic_rev_low = cyrillic_lower[::-1]

    for ch in text:
        # Hindi
        if ch in hindi_alphabet:
            idx = hindi_alphabet.index(ch)
            result += hindi_reverse[idx]
            continue

        # Latin lower
        if ch in latin_lower:
            idx = latin_lower.index(ch)
            result += latin_lower[::-1][idx]
            continue

        # Latin upper
        if ch in latin_upper:
            idx = latin_upper.index(ch)
            result += latin_upper[::-1][idx]
            continue

        # Cyrillic lower
        if ch in cyrillic_lower:
            idx = cyrillic_lower.index(ch)
            result += cyrillic_rev_low[idx]
            continue

        # Cyrillic upper
        if ch in cyrillic_upper:
            idx = cyrillic_upper.index(ch)
            result += cyrillic_rev_up[idx]
            continue

        # Other chars unchanged
        result += ch

    return result


# Multiple Cipher (Caesar then Reverse)
def multiple_cipher_encrypt(text: str, shift: int) -> str:
    return reverse_cipher(caesar_cipher(text, shift))


def multiple_cipher_decrypt(text: str, shift: int) -> str:
    return caesar_cipher(reverse_cipher(text), -shift)


# .................... Main UI/UX .........................
root = tk.Tk()

# scrollbar.....................
style = ttk.Style()
style.theme_use("default")
style.configure(
    "Vertical.TScrollbar",
    background="#000000",
    troughcolor="#111111",
    bordercolor="#000000",
    arrowcolor="#ffffff"
)


try:
    root.iconbitmap(APP_ICON)
except Exception:
    pass

root.withdraw()  
root.title("WhisperKey")
root.geometry("750x900")
root.configure(bg="#ffffff")

# .................. LOADING SCREEN ......................
splash = tk.Toplevel()
splash.overrideredirect(True)  # no title bar
splash.configure(bg="#000000")


try:
    splash_logo = tk.PhotoImage(file=APP_LOGO)
    logo_label = tk.Label(splash, image=splash_logo, bg="#000000")
    logo_label.pack(padx=40, pady=(30, 10))
except Exception:
    logo_label = tk.Label(
        splash,
        text="WhisperKey",
        font=("Poppins", 26, "bold"),
        bg="#000000",
        fg="#00ffee",
    )
    logo_label.pack(padx=40, pady=(30, 10))

loading_label = tk.Label(
    splash,
    text="Loading your secrets...",
    font=("Segoe UI", 11),
    bg="#000000",
    fg="#00ffee",
)
loading_label.pack(pady=(0, 20))
splash.update_idletasks()
sw = splash.winfo_screenwidth()
sh = splash.winfo_screenheight()
w = splash.winfo_width()
h = splash.winfo_height()
x = (sw // 2) - (w // 2)
y = (sh // 2) - (h // 2)
splash.geometry(f"{w}x{h}+{x}+{y}")

#........................ Opening Window ...................

def show_main_window():
    splash.destroy()
    root.deiconify() 
    root.state('zoomed')


# Main Window After 2 Seconds.....................(Loading Screen)
root.after(2000, show_main_window)


# .......................... SCROLL WRAPPER ................................
scroll_canvas = tk.Canvas(root, bg="#ffffff", highlightthickness=0)
scroll_canvas.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(root, orient="vertical", style="Vertical.TScrollbar", command=scroll_canvas.yview)
scrollbar.pack(side="right", fill="y")

scroll_canvas.configure(yscrollcommand=scrollbar.set)

scroll_frame = tk.Frame(scroll_canvas, bg="#ffffff")
card_window = scroll_canvas.create_window((0, 0), window=scroll_frame, anchor="n")


def _update_scroll_region(event=None):
    scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))


scroll_frame.bind("<Configure>", _update_scroll_region)


def _resize_canvas(event):
    scroll_canvas.itemconfig(card_window, width=event.width)


scroll_canvas.bind("<Configure>", _resize_canvas)


def _on_mousewheel_canvas(event):
    direction = -1 if event.delta > 0 else 1
    scroll_canvas.yview_scroll(direction, "units")
    return "break"


# .............. Text Helpers ..................
def set_text(widget, text: str):
    prev = widget.cget("state")
    if prev == "disabled":
        widget.configure(state="normal")
    widget.delete("1.0", tk.END)
    widget.insert("1.0", text)
    widget.configure(state=prev)


def get_text(widget) -> str:
    prev = widget.cget("state")
    if prev == "disabled":
        widget.configure(state="normal")
        value = widget.get("1.0", tk.END).rstrip("\n")
        widget.configure(state=prev)
    else:
        value = widget.get("1.0", tk.END).rstrip("\n")
    return value


# ..................... Card ...............
card = tk.Frame(scroll_frame, bg="white", bd=1, relief="solid")
card.pack(pady=20, padx=40, fill="both", expand=True)

root.bind_all("<MouseWheel>", _on_mousewheel_canvas)

header = tk.Label(
    card,
    text="WhisperKey",
    font=("Poppins", 24, "bold"),
    bg="white",
    fg="#0066ff",
)
header.pack(pady=15)


# ................ Input Part ...............................
input_frame = tk.Frame(card, bg="#f4f8ff", bd=1, relief="solid")
input_frame.pack(pady=10, padx=20, fill="x")

lbl_msg = tk.Label(
    input_frame,
    text="Enter Message:",
    font=("Segoe UI", 11, "bold"),
    bg="#f4f8ff",
    fg="#0b2747",
)
lbl_msg.pack(pady=5)

input_inner = tk.Frame(input_frame, bg="#f4f8ff")
input_inner.pack(fill="x", pady=(0, 5))

entry_text = tk.Text(input_inner, width=55, height=6, wrap="word", font=("Segoe UI", 10))
entry_text.pack(side="left", fill="both", expand=True)

input_scroll = tk.Scrollbar(input_inner, command=entry_text.yview)
input_scroll.pack(side="right", fill="y")
entry_text.configure(yscrollcommand=input_scroll.set)


# .................. Modes Part .....................
mode_frame = tk.Frame(card, bg="white")
mode_frame.pack(pady=10)

mode_var = tk.StringVar(value="Caesar Cipher")

lbl_mode = tk.Label(
    mode_frame,
    text="Encryption Mode:",
    bg="white",
    font=("Segoe UI", 11, "bold"),
    fg="#0b2747",
)
lbl_mode.grid(row=0, column=0, padx=5)

mode_dropdown = ttk.Combobox(
    mode_frame,
    textvariable=mode_var,
    width=28,
    values=[
        "Caesar Cipher",
        "Reverse Cipher",
        "Atbash Cipher",
        "Multiple Cipher (Caesar + Reverse)",
    ],
)
mode_dropdown.grid(row=0, column=1, padx=10)

# ............. Shift Key For Caeser/ Multiple Cipher ..............
shift_frame = tk.Frame(card, bg="white")
shift_frame.pack(pady=5)

lbl_shift = tk.Label(
    shift_frame,
    text="Shift (Caesar / Multiple):",
    bg="white",
    font=("Segoe UI", 11, "bold"),
    fg="#0077ff",
)
lbl_shift.grid(row=0, column=0)

entry_shift = tk.Entry(shift_frame, width=10, bd=1, relief="solid")
entry_shift.grid(row=0, column=1, padx=10)


# ............ Strength Meter ...................
def calc_strength(text: str, mode: str) -> str:
    if mode == "Caesar Cipher":
        return "Weak" if len(text) < 5 else "Moderate"
    return {
        "Reverse Cipher": "Weak",
        "Atbash Cipher": "Strong",
        "Multiple Cipher (Caesar + Reverse)": "Strong",
    }.get(mode, "Normal")


strength_var = tk.StringVar(value="Strength: Normal")
strength_label = tk.Label(
    card,
    textvariable=strength_var,
    font=("Segoe UI", 11, "bold"),
    bg="white",
    fg="#0066ff",
)
strength_label.pack(pady=5)

strength_bar = tk.Frame(card, bg="#ffffff", height=10)
strength_bar.pack(pady=5, padx=40, fill="x")

strength_fill = tk.Frame(strength_bar, bg="#006eff", height=10, width=80)
strength_fill.pack(side="left")


def update_strength_bar(level: str) -> None:
    colors = {"Weak": "#FF0000", "Moderate": "#ffff00", "Strong": "#00ff6a"}
    widths = {"Weak": 200, "Moderate": 400, "Strong": 800}
    strength_fill.configure(width=widths.get(level, 80), bg=colors.get(level, "#1a73e8"))


# .............. Output Part .................
output_frame = tk.Frame(card, bg="#000000", bd=1, relief="solid")
output_frame.pack(pady=10, padx=20, fill="x")

lbl_out = tk.Label(
    output_frame,
    text="Output:",
    font=("Segoe UI", 11, "bold"),
    bg="#00fff2",
    fg="#0077ff",
)
lbl_out.pack(pady=5)

output_inner = tk.Frame(output_frame, bg="#f4f8ff")
output_inner.pack(fill="x", pady=(0, 5))

output = tk.Text(output_inner, width=55, height=6, wrap="word", font=("Segoe UI", 10), state="disabled")
output.pack(side="left", fill="both", expand=True)

output_scroll = tk.Scrollbar(output_inner, command=output.yview)
output_scroll.pack(side="right", fill="y")
output.configure(yscrollcommand=output_scroll.set)


def create_button(parent, text, cmd, width=12):
    return tk.Button(
        parent,
        text=text,
        command=cmd,
        bg="#006eff",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        width=width,
        bd=0,
    )


copy_btn = create_button(
    output_frame,
    "Copy Output",
    lambda: (root.clipboard_clear(), root.clipboard_append(get_text(output))),
)
copy_btn.pack(pady=5)


# ................. Message History Part .....................
history_label = tk.Label(
    card,
    text="Message History",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    fg="#000000",
)
history_label.pack(pady=5)

history_frame = tk.Frame(card, bg="#000000", bd=1, relief="solid")
history_frame.pack(pady=5, padx=20, fill="both")

history_list = tk.Listbox(history_frame, height=8, font=("Segoe UI", 10))
history_list.pack(side="left", fill="both", expand=True)

history_scroll = tk.Scrollbar(history_frame, command=history_list.yview)
history_scroll.pack(side="right", fill="y")

history_list.configure(yscrollcommand=history_scroll.set)


# ............... Undo And Redo Part ...........................
undo_stack = []
redo_stack = []


def push_undo(state):
    undo_stack.append(state)
    if len(undo_stack) > 50:
        undo_stack.pop(0)


def undo():
    if not undo_stack:
        messagebox.showinfo("Undo", "Nothing to undo")
        return
    state = undo_stack.pop()
    redo_stack.append((get_text(entry_text), get_text(output)))
    set_text(entry_text, state[0])
    set_text(output, state[1])


def redo():
    if not redo_stack:
        messagebox.showinfo("Redo", "Nothing to redo")
        return
    state = redo_stack.pop()
    push_undo((get_text(entry_text), get_text(output)))
    set_text(entry_text, state[0])
    set_text(output, state[1])


# .................... All The Process ........................
def process(action: str) -> None:
    text = get_text(entry_text)
    mode = mode_var.get()

    push_undo((text, get_text(output)))
    redo_stack.clear()

    if mode == "Caesar Cipher":
        try:
            shift = int(entry_shift.get())
        except ValueError:
            messagebox.showerror("Error", "Shift must be a number")
            return
        result = caesar_cipher(text, shift if action == "encrypt" else -shift)

    elif mode == "Reverse Cipher":
        result = reverse_cipher(text)

    elif mode == "Atbash Cipher":
        result = atbash_cipher(text)

    elif mode == "Multiple Cipher (Caesar + Reverse)":
        try:
            shift = int(entry_shift.get())
        except ValueError:
            messagebox.showerror("Error", "Shift must be a number")
            return
        if action == "encrypt":
            result = multiple_cipher_encrypt(text, shift)
        else:
            result = multiple_cipher_decrypt(text, shift)

    else:
        result = text

    set_text(output, result)

    level = calc_strength(text, mode)
    strength_var.set(f"Strength: {level}")
    update_strength_bar(level)
    history_list.insert(tk.END, f"{action.upper()} [{mode}]: {result}")


# .................... Buttons ..................................
btn_frame = tk.Frame(card, bg="#111111")
btn_frame.pack(pady=15)


def pro_button(text, cmd):
    return create_button(btn_frame, text, cmd, width=14)


pro_button("Encrypt", lambda: process("encrypt")).grid(row=0, column=0, padx=10, pady=10)
pro_button("Decrypt", lambda: process("decrypt")).grid(row=0, column=1, padx=10, pady=10)


# ................... Clear History .........................
def clear_history():
    history_list.delete(0, tk.END)


# ................ Open / Save File Part .......................
def open_file():
    path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if path:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        set_text(entry_text, content)


def save_file():
    path = filedialog.asksaveasfilename(
        defaultextension=".txt", filetypes=[("Text Files", "*.txt")]
    )
    if path:
        with open(path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(get_text(output))
        messagebox.showinfo("Saved", "File saved successfully")


# .................. Toogle Theme Part .........................
theme_mode = tk.StringVar(value="light")


def toggle_theme():
    dark = theme_mode.get() == "light"
    bg_root = "#000000" if dark else "#dbe7f5"
    bg_card = "#000000" if dark else "white"
    bg_panel = "#1E1B1B" if dark else "#f4f8ff"
    bg_history = "#0d0d0d" if dark else "#ffffff"
    fg_main = "#00F7FF" if dark else "#000000"
    fg_text = "white" if dark else "#000000"

    root.configure(bg=bg_root)
    scroll_canvas.configure(bg=bg_root)
    scroll_frame.configure(bg=bg_root)
    card.configure(bg=bg_card)
    input_frame.configure(bg=bg_panel)
    output_frame.configure(bg=bg_panel)
    history_frame.configure(bg=bg_history)
    mode_frame.configure(bg=bg_card)
    shift_frame.configure(bg=bg_card)
    btn_frame.configure(bg=bg_card)
    extra_frame.configure(bg=bg_card)

    if dark:
        header.configure(bg=bg_card, fg="#00ffee")  
    else:
        header.configure(bg=bg_card, fg=fg_main)   

    lbl_msg.configure(bg=bg_panel, fg=fg_text)
    lbl_out.configure(bg=bg_panel, fg=fg_text)
    history_label.configure(bg=bg_card, fg=fg_main)
    strength_label.configure(bg=bg_card, fg=fg_main)
    lbl_mode.configure(bg=bg_card, fg=fg_text)
    lbl_shift.configure(bg=bg_card, fg=fg_text)

    strength_bar.configure(bg="#555555" if dark else "#cccccc")

    entry_text.configure(bg=bg_panel, fg=fg_text, insertbackground=fg_text)
    output.configure(bg=bg_panel, fg=fg_text, insertbackground=fg_text)
    history_list.configure(bg=bg_history, fg=fg_main)
    entry_shift.configure(bg=bg_panel, fg=fg_text, insertbackground=fg_text)

    
    theme_mode.set("dark" if dark else "light")


# ................ Buttons At The End ........................
extra_frame = tk.Frame(card, bg="white")
extra_frame.pack(pady=20)

create_button(extra_frame, "Open File", open_file).grid(row=0, column=0, padx=5)
create_button(extra_frame, "Save File", save_file).grid(row=0, column=1, padx=5)
create_button(extra_frame, "Undo", undo).grid(row=0, column=2, padx=5)
create_button(extra_frame, "Redo", redo).grid(row=0, column=3, padx=5)
create_button(extra_frame, "Clear History", clear_history).grid(row=0, column=4, padx=5)
create_button(extra_frame, "Toggle Theme", toggle_theme).grid(row=0, column=5, padx=5)

# This Make The App to Open In Dark Theme As Default................
toggle_theme()

root.mainloop()