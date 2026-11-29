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
original_numbers = [] # for log
stats = {}
events = None
running = False
after_id = None
sorted_positions = set()
current_highlight = ()
current_action = ""
selected_algorithm = ""

# exists only while the program is open
comparison_results = []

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
    borderwidth=0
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
    background=INPUT_COLOR,
    foreground=TEXT_COLOR,
    arrowcolor=TEXT_COLOR,
    padding=5,
    font=(UI_FONT, FONT_SIZE),
    borderwidth=0,
    relief="flat",
    bordercolor=INPUT_COLOR,
    lightcolor=INPUT_COLOR,
    darkcolor=INPUT_COLOR,
    focuscolor=INPUT_COLOR
)

style.map(
    "TCombobox",
    fieldbackground=[
        ("readonly", INPUT_COLOR)
    ],
    background=[
        ("readonly", INPUT_COLOR)
    ],
    foreground=[
        ("readonly", TEXT_COLOR)
    ],
    bordercolor=[
        ("readonly", INPUT_COLOR),
        ("focus", INPUT_COLOR)
    ],
    lightcolor=[
        ("readonly", INPUT_COLOR)
    ],
    darkcolor=[
        ("readonly", INPUT_COLOR)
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

#styling for log
style.configure(
    "Results.Treeview",
    background=PANEL_COLOR,
    fieldbackground=PANEL_COLOR,
    foreground=TEXT_COLOR,
    rowheight=28,
    font=(UI_FONT, 11),
    borderwidth=0,
    relief="flat",
    bordercolor=PANEL_COLOR,
    lightcolor=PANEL_COLOR,
    darkcolor=PANEL_COLOR,
    focuscolor=PANEL_COLOR
)

style.map(
    "Results.Treeview",
    background=[
        ("selected", INPUT_COLOR)
    ],
    foreground=[
        ("selected", TEXT_COLOR)
    ],
    bordercolor=[
        ("focus", PANEL_COLOR)
    ],
    lightcolor=[
        ("focus", PANEL_COLOR)
    ],
    darkcolor=[
        ("focus", PANEL_COLOR)
    ]
)

style.configure(
    "Results.Treeview.Heading",
    background=INPUT_COLOR,
    foreground=TEXT_COLOR,
    font=(UI_FONT, 11, "bold"),
    relief="flat",
    borderwidth=0,
    bordercolor=INPUT_COLOR,
    lightcolor=INPUT_COLOR,
    darkcolor=INPUT_COLOR,
    padding=(6, 8)
)

style.map(
    "Results.Treeview.Heading",
    background=[
        ("active", "#676767")
    ],
    foreground=[
        ("active", TEXT_COLOR)
    ]
)

style.configure(
    "Results.Vertical.TScrollbar",
    background=INPUT_COLOR,
    troughcolor=BG_COLOR,
    arrowcolor=TEXT_COLOR,
    borderwidth=0
)

style.map(
    "Results.Vertical.TScrollbar",
    background=[
        ("active", "#676767"),
        ("pressed", PANEL_COLOR)
    ]
)

#the input for visualizer window
controls = ttk.Frame(root, padding=15)
controls.grid(row=0, column=0, sticky="ew")

#integer input
ttk.Label(
    controls,
    text="Enter integers (separated by commas):"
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
    text=(
        "Comparisons: 0 | Swaps: 0 | "
        "Writes: 0 | Peak Aux: 0"
    ),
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

results_frame = ttk.Frame(root, padding=(15, 5))
results_frame.grid(
    row=2,
    column=0,
    sticky="ew"
)

results_frame.columnconfigure(
    0,
    weight=1
)

ttk.Label(
    results_frame,
    text="Log"
).grid(
    row=0,
    column=0,
    sticky="w",
    pady=(0, 5)
)

result_columns = (
    "run",
    "algorithm",
    "input",
    "output",
    "comparisons",
    "swaps",
    "writes",
    "peak_aux"
)

results_table = ttk.Treeview(
    results_frame,
    columns=result_columns,
    show="headings",
    height=5,
    style="Results.Treeview",
    takefocus=False
)

results_table.heading(
    "run",
    text="Run"
)
results_table.heading(
    "algorithm",
    text="Algorithm"
)
results_table.heading(
    "input",
    text="Integer Input"
)
results_table.heading(
    "output",
    text="Sorted Output"
)
results_table.heading(
    "comparisons",
    text="Comparisons"
)
results_table.heading(
    "swaps",
    text="Swaps"
)
results_table.heading(
    "writes",
    text="Writes"
)
results_table.heading(
    "peak_aux",
    text="Peak Aux"
)

results_table.column(
    "run",
    width=45,
    anchor="center",
    stretch=False
)
results_table.column(
    "algorithm",
    width=115,
    anchor="center"
)
results_table.column(
    "input",
    width=180,
    anchor="w"
)
results_table.column(
    "output",
    width=180,
    anchor="w"
)
results_table.column(
    "comparisons",
    width=100,
    anchor="center"
)
results_table.column(
    "swaps",
    width=65,
    anchor="center"
)
results_table.column(
    "writes",
    width=65,
    anchor="center"
)
results_table.column(
    "peak_aux",
    width=75,
    anchor="center"
)

results_scrollbar = ttk.Scrollbar(
    results_frame,
    orient="vertical",
    command=results_table.yview,
    style="Results.Vertical.TScrollbar"
)

results_table.configure(
    yscrollcommand=results_scrollbar.set
)

results_table.grid(
    row=1,
    column=0,
    sticky="ew"
)

results_scrollbar.grid(
    row=1,
    column=1,
    sticky="ns"
)


#buttons for visualizer window
footer = ttk.Frame(root, padding=10)
footer.grid(row=3, column=0, sticky="ew")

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

#button for resetting log
clear_results_button = ttk.Button(
    buttons,
    text="Clear Results"
)

clear_results_button.pack(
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
            f"Writes: {stats.get('writes', 0)} | "
            f"Peak Aux: {stats.get('peak_aux', 0)}"
        )
    )
    
#logs the comparison results
#logs the comparison results
def add_comparison_result():
    result = {
        "run": len(comparison_results) + 1,
        "algorithm": selected_algorithm,
        "input": original_numbers.copy(),
        "output": numbers.copy(),
        "comparisons": stats.get("comparisons", 0),
        "swaps": stats.get("swaps", 0),
        "writes": stats.get("writes", 0),
        "peak_aux": stats.get("peak_aux", 0)
    }

    comparison_results.append(result)

    input_text = ", ".join(
        str(value) for value in result["input"]
    )

    output_text = ", ".join(
        str(value) for value in result["output"]
    )

    row_id = results_table.insert(
        "",
        "end",
        values=(
            result["run"],
            result["algorithm"],
            input_text,
            output_text,
            result["comparisons"],
            result["swaps"],
            result["writes"],
            result["peak_aux"]
        )
    )

    results_table.see(row_id)

    # Automatically show the newest result
    newest_row = results_table.get_children()[-1]
    results_table.see(newest_row)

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
        add_comparison_result()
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
    global numbers, original_numbers
    global stats, events, running
    global current_highlight, current_action
    global after_id, selected_algorithm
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

    original_numbers = numbers.copy()

    current_highlight = ()
    current_action = ""

    #gets the selected algorithm
    selected = algorithm_choice.get()
    selected_algorithm = selected

    #create the sorting generator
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

def clear_results():
    comparison_results.clear()

    for row in results_table.get_children():
        results_table.delete(row)

start_button.config(command=start_sort)
reset_button.config(command=reset_sort)
clear_results_button.config(command=clear_results)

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