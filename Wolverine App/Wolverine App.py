import tkinter as tk
from tkinter import ttk, filedialog
from wolverine_checker import run_reconciliation

wolv_path = ""
fog_path = ""

def select_wolv_file():
    global wolv_path
    wolv_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    btn_wolv.config(text=f"Wolverine: {wolv_path.split('/')[-1]}")

def select_fog_file():
    global fog_path
    fog_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    btn_fog.config(text=f"Fog: {fog_path.split('/')[-1]}")

def run():
    if not wolv_path or not fog_path:
        return

    df = run_reconciliation(wolv_path, fog_path)

    display_cols = ["Buy/Sell", "Symbol", "Quantity", "Price_wolv", "Price_fog",
                    "Clearing Instructions", "Relevant Sub Account", "Issue"]

    tree.delete(*tree.get_children())
    tree["columns"] = display_cols

    for col in display_cols:
        tree.heading(col, text=col)
        tree.column(col, width=150)

    for index, row in df[display_cols].iterrows():
        if row["Issue"] == "Match":
            tree.insert("", "end", values=list(row), tags=("match",))
        else:
            tree.insert("", "end", values=list(row), tags=("mismatch",))

    tree.tag_configure("match", background="lightgreen")
    tree.tag_configure("mismatch", background="lightcoral")

# Build UI
root = tk.Tk()
root.title("Wolverine Reconciliation")
root.geometry("1200x600")

btn_frame = tk.Frame(root)
btn_frame.pack(fill="x", pady=10)

btn_wolv = tk.Button(btn_frame, text="Select Wolverine File", command=select_wolv_file)
btn_wolv.pack(side="left", padx=10)

btn_fog = tk.Button(btn_frame, text="Select Fog File", command=select_fog_file)
btn_fog.pack(side="left", padx=10)

btn_run = tk.Button(btn_frame, text="Run", command=run)
btn_run.pack(side="left", padx=10)

frame = tk.Frame(root)
frame.pack(fill="both", expand=True)

tree = ttk.Treeview(frame, show="headings")
tree.pack(fill="both", expand=True)

root.mainloop()