import tkinter as tk
from tkinter import ttk, messagebox
import algorithm_project as project

#background colors
BG_COLOR = "#1D1D1D"
PANEL_COLOR = "#3D3D3D"
INPUT_COLOR = "#5D5D5D"
TEXT_COLOR = "#FFFFFF"
SECONDARY_TEXT = "#A5A5A5"

#sorting animation colors
UNSORTED_COLOR = "#ff0000"
COMPARE_COLOR = "#002fff"
SWAP_COLOR = "#ff8800"
SORTED_COLOR = "#00ff00"

#font settings
UI_FONT = "Arial"
NUMBER_FONT = "Consolas"
FONT_SIZE = 13

#fixed animation delay for sorting
ANIMATION_DELAY = 400

#application state
numbers = []
stats = {}
events = None
running = False
after_id = None
sorted_positions = set()
current_highlight = ()
current_action = ""

#algorithm visualizer window
root = tk.Tk()
root.title("Sorting Algorithm Visualizer")
root.geometry("1000x600")
root.minsize(650, 450)
root.configure(bg=BG_COLOR)
root.columnconfigure(0, weight=1)
root.rowconfigure(1, weight=1)

#setting theme for window
style = ttk.Style(root)
style.theme_use("clam")

#setting tkinter frame for background color
style.configure(
    "TFrame",
    background=BG_COLOR
)

#label color and font
style.configure(
    "TLabel",
    background=BG_COLOR,
    foreground=TEXT_COLOR,
    font=(UI_FONT, FONT_SIZE)
)

#button color and font
style.configure(
    "TButton",
    background=PANEL_COLOR,
    foreground=TEXT_COLOR,
    padding=9,
    font=(UI_FONT, FONT_SIZE),
    borderwidth=1
)

style.map(
    "TButton",
    background=[
        ("active", INPUT_COLOR),
        ("pressed", "#676767")
    ],
    foreground=[
        ("disabled", SECONDARY_TEXT)
    ]
)

#dropdown list color and font
style.configure(
    "TCombobox",
    fieldbackground=INPUT_COLOR,
    background=PANEL_COLOR,
    foreground=TEXT_COLOR,
    arrowcolor=TEXT_COLOR,
    padding=5,
    font=(UI_FONT, FONT_SIZE)
)

style.map(
    "TCombobox",
    fieldbackground=[
        ("readonly", INPUT_COLOR)
    ],
    foreground=[
        ("readonly", TEXT_COLOR)
    ]
)

root.option_add(
    "*TCombobox*Listbox.background", INPUT_COLOR
)
root.option_add(
    "*TCombobox*Listbox.foreground", TEXT_COLOR
)
root.option_add(
    "*TCombobox*Listbox.selectBackground", "#676767"
)
root.option_add(
    "*TCombobox*Listbox.selectForeground", TEXT_COLOR
)

#the input for visualizer window
controls = ttk.Frame(root, padding=15)
controls.grid(row=0, column=0, sticky="ew")

#integer input
ttk.Label(
    controls,
    text="Enter integers:"
).pack(anchor="w")

number_entry = tk.Entry(
    controls,
    bg=INPUT_COLOR,
    fg=TEXT_COLOR,
    insertbackground=TEXT_COLOR,
    font=(UI_FONT, FONT_SIZE),
    relief="flat"
)

number_entry.insert(0, "")

number_entry.pack(
    fill="x",
    pady=(5, 12),
    ipady=7
)

#dropdown list for algorithm selection
ttk.Label(
    controls,
    text="Select algorithm:"
).pack(anchor="w")

algorithm_choice = ttk.Combobox(
    controls,
    values=list(project.ALGORITHMS.keys()),
    state="readonly"
)

algorithm_choice.current(0)
algorithm_choice.pack(
    fill="x",
    pady=(5, 12)
)

#sorting stats
stats_label = ttk.Label(
    controls,
    text="Comparisons: 0 | Swaps: 0 | Writes: 0",
    font=(UI_FONT, FONT_SIZE)
)

stats_label.pack(
    anchor="w",
    pady=(8, 5)
)

#algorithm visualization canvas
canvas = tk.Canvas(
    root,
    bg=PANEL_COLOR,
    highlightthickness=0
)

canvas.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=15,
    pady=10
)

#buttons for visualizer window
footer = ttk.Frame(root, padding=10)
footer.grid(row=2, column=0, sticky="ew")

buttons = ttk.Frame(footer)
buttons.pack(pady=5)

#button for start sort
start_button = ttk.Button(
    buttons,
    text="Start Sorting"
)

start_button.pack(
    side="left",
    padx=8
)

#button for resetting sort
reset_button = ttk.Button(
    buttons,
    text="Reset"
)

reset_button.pack(
    side="left",
    padx=8
)

#color-coded bars for visualization of sorting algorithms
def draw_bars():
    canvas.delete("all")
    if not numbers:
        return

    width = max(canvas.winfo_width(), 100)
    height = max(canvas.winfo_height(), 100)
    bar_width = width / len(numbers)
    minimum = min(numbers)
    maximum = max(numbers)

    #this normalizes the bars to not be too tall or too short
    value_range = maximum - minimum + 1
    for i, value in enumerate(numbers):
        normalized = (
            (value - minimum + 1) / value_range
        )

        bar_height = max(
            10,
            normalized * (height - 55)
        )

        gap = min(5, bar_width * 0.1)

        x1 = i * bar_width + gap
        x2 = (i + 1) * bar_width - gap
        y1 = height - 25 - bar_height
        y2 = height - 25

        #selecting the color based on current operation
        if i in sorted_positions:
            color = SORTED_COLOR
        elif i in current_highlight:
            if current_action in ("swap", "write"):
                color = SWAP_COLOR
            else:
                color = COMPARE_COLOR
        else:
            color = UNSORTED_COLOR

        #drawing the bar
        canvas.create_rectangle(
            x1,y1,x2,y2,
            fill=color,
            outline=""
        )

        #displays the corresponding integer under the bar
        if len(numbers) <= 30:
            canvas.create_text(
                (x1 + x2) / 2,
                height - 12,
                text=str(value),
                fill=TEXT_COLOR,
                font=(NUMBER_FONT, 10)
            )

#updates the comparisons, swaps, and writes
def update_stats():
    stats_label.config(
        text=(
            f"Comparisons: {stats.get('comparisons', 0)} | "
            f"Swaps: {stats.get('swaps', 0)} | "
            f"Writes: {stats.get('writes', 0)}"
        )
    )

#ends the animation
def stop_animation():
    global running, after_id
    running = False
    if after_id is not None:
        root.after_cancel(after_id)
        after_id = None

#this processes the sorting operation one at a time
def next_step():
    global running, after_id
    global current_highlight, current_action

    if not running:
        return
    after_id = None
    try:
        event = next(events)

    except StopIteration:
        running = False

        #marks every element as sorted
        sorted_positions.update(
            range(len(numbers))
        )

        current_highlight = ()
        current_action = ""
        draw_bars()
        update_stats()
        start_button.config(state="normal")
        return

    action = event[0]
    current_action = action
    current_highlight = ()

    #compares two elements
    if action == "compare":
        current_highlight = (
            event[1],
            event[2]
        )

    #swaps two elements
    elif action == "swap":
        current_highlight = (
            event[1],
            event[2]
        )

    #writes an element into the array
    elif action == "write":
        current_highlight = (
            event[1],
        )

    #marks an element as sorted
    elif action == "sorted":
        sorted_positions.add(event[1])

    #redraws the visualization
    draw_bars()

    #updates the stats
    update_stats()

    #sets up next animation step
    after_id = root.after(
        ANIMATION_DELAY,
        next_step
    )

#starts the selected sorting algorithm
def start_sort():
    global numbers, stats, events, running
    global current_highlight, current_action
    global after_id
    stop_animation()

    #reads and validates input
    try:
        numbers = [
            int(value.strip())
            for value in number_entry.get().split(",")
        ]

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter integers separated by commas."
        )
        return

    if not numbers:
        messagebox.showerror(
            "Invalid Input",
            "Please enter at least one integer."
        )
        return

    #resets statistics
    stats = project.new_stats()
    sorted_positions.clear()

    current_highlight = ()
    current_action = ""

    #gets the selected algorithm
    selected = algorithm_choice.get()

    #create sorting generator
    events = project.ALGORITHMS[selected](
        numbers,
        stats
    )

    running = True
    start_button.config(
        state="disabled"
    )

    #displays initial bars and statistics
    draw_bars()
    update_stats()

    #start sorting animation
    after_id = root.after(
        ANIMATION_DELAY,
        next_step
    )

#resets the visualization and stats
def reset_sort():
    global numbers, stats, events
    global current_highlight, current_action
    stop_animation()

    numbers = []
    stats = {}
    events = None
    sorted_positions.clear()
    current_highlight = ()
    current_action = ""

    #deletes visualization
    canvas.delete("all")

    #resets stats
    update_stats()

    #enable the Start Sorting button again
    start_button.config(
        state="normal"
    )

start_button.config(command=start_sort)
reset_button.config(command=reset_sort)

#makes it so bar visualization can resize when expanding window
canvas.bind(
    "<Configure>",
    lambda event: draw_bars()
)

#closes window and visualization
def close_window():
    stop_animation()
    root.destroy()
root.protocol("WM_DELETE_WINDOW", close_window)

#runs application
root.mainloop()