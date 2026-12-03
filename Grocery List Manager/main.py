"""
main.py — Entry point for the Grocery List Manager.
"""

import tkinter as tk
from models import DataStore
from app import GroceryApp


def main() -> None:
    root = tk.Tk()
    root.title("Grocery List Manager")
    root.minsize(900, 600)

    store = DataStore()

    app = GroceryApp(root, store)
    app.pack(fill=tk.BOTH, expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()
