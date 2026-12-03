"""
app.py — All Tkinter UI for the Grocery List Manager.

Classes:
    GroceryApp          — root frame, two-panel layout
    ListManagerFrame    — left sidebar: create/switch/rename/delete lists
    GroceryListFrame    — right main panel: scrollable category view + toolbar
    CategoryGroupFrame  — one category header + its item rows
    ItemRowFrame        — a single item row with check/edit/delete controls
    AddEditItemDialog   — modal dialog for adding or editing an item
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Callable, Optional

from models import DataStore, GroceryList, Item, DEFAULT_CATEGORIES, DEFAULT_UNITS


# ---------------------------------------------------------------------------
# GroceryApp — root frame
# ---------------------------------------------------------------------------

class GroceryApp(tk.Frame):
    def __init__(self, master: tk.Tk, store: DataStore) -> None:
        super().__init__(master)
        self.store = store

        # Sidebar (fixed width)
        self.sidebar = ListManagerFrame(self, store, on_list_changed=self._on_list_changed)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        # Vertical separator
        ttk.Separator(self, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y)

        # Main panel (expands)
        self.main_panel = GroceryListFrame(self, store)
        self.main_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _on_list_changed(self) -> None:
        self.main_panel.refresh()


# ---------------------------------------------------------------------------
# ListManagerFrame — left sidebar
# ---------------------------------------------------------------------------

class ListManagerFrame(tk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        store: DataStore,
        on_list_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, width=220, bg="#f0f0f0")
        self.pack_propagate(False)
        self.store = store
        self.on_list_changed = on_list_changed

        # Header
        tk.Label(
            self, text="My Lists", font=("TkDefaultFont", 12, "bold"),
            bg="#f0f0f0", anchor="w", padx=8, pady=6,
        ).pack(fill=tk.X)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X)

        # Listbox + scrollbar
        list_frame = tk.Frame(self, bg="#f0f0f0")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.listbox = tk.Listbox(
            list_frame, yscrollcommand=scrollbar.set, selectmode=tk.SINGLE,
            activestyle="dotbox", relief=tk.FLAT, bg="#f0f0f0",
            highlightthickness=0, font=("TkDefaultFont", 10),
        )
        scrollbar.config(command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        # Buttons
        btn_frame = tk.Frame(self, bg="#f0f0f0")
        btn_frame.pack(fill=tk.X, padx=4, pady=4)

        ttk.Button(btn_frame, text="+ New List", command=self._new_list).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Rename", command=self._rename_list).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Delete", command=self._delete_list).pack(fill=tk.X, pady=2)

        self.refresh()

    # ------------------------------------------------------------------

    def refresh(self) -> None:
        """Repopulate the listbox; re-select the active list."""
        self.listbox.delete(0, tk.END)
        active_idx = None
        for i, gl in enumerate(self.store.lists):
            self.listbox.insert(tk.END, gl.name)
            if gl is self.store.active_list:
                active_idx = i
        if active_idx is not None:
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(active_idx)
            self.listbox.activate(active_idx)

    def _selected_index(self) -> Optional[int]:
        sel = self.listbox.curselection()
        return sel[0] if sel else None

    def _on_select(self, _event: tk.Event) -> None:
        idx = self._selected_index()
        if idx is None:
            return
        self.store.set_active(self.store.lists[idx])
        self.on_list_changed()

    def _new_list(self) -> None:
        name = simpledialog.askstring("New List", "List name:", parent=self)
        if not name or not name.strip():
            return
        name = name.strip()
        gl = self.store.add_list(name)
        self.store.set_active(gl)
        self.refresh()
        self.on_list_changed()

    def _rename_list(self) -> None:
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Rename", "Please select a list first.", parent=self)
            return
        gl = self.store.lists[idx]
        new_name = simpledialog.askstring(
            "Rename List", "New name:", initialvalue=gl.name, parent=self
        )
        if not new_name or not new_name.strip():
            return
        self.store.rename_list(gl, new_name.strip())
        self.refresh()
        self.on_list_changed()

    def _delete_list(self) -> None:
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Delete", "Please select a list first.", parent=self)
            return
        gl = self.store.lists[idx]
        if gl.items:
            if not messagebox.askyesno(
                "Delete List",
                f'"{gl.name}" has {len(gl.items)} item(s). Delete anyway?',
                parent=self,
            ):
                return
        self.store.delete_list(gl)
        self.refresh()
        self.on_list_changed()


# ---------------------------------------------------------------------------
# GroceryListFrame — right main panel
# ---------------------------------------------------------------------------

class GroceryListFrame(tk.Frame):
    def __init__(self, master: tk.Widget, store: DataStore) -> None:
        super().__init__(master)
        self.store = store

        # -- Toolbar --
        toolbar = tk.Frame(self, bg="#ffffff", pady=6)
        toolbar.pack(fill=tk.X, padx=12)

        self.list_title_label = tk.Label(
            toolbar, text="", font=("TkDefaultFont", 13, "bold"),
            bg="#ffffff", anchor="w",
        )
        self.list_title_label.pack(side=tk.LEFT)

        self.total_label = tk.Label(
            toolbar, text="Total: $0.00", font=("TkDefaultFont", 11),
            bg="#ffffff", fg="#444444",
        )
        self.total_label.pack(side=tk.RIGHT, padx=(0, 4))

        self.add_btn = ttk.Button(toolbar, text="+ Add Item", command=self._add_item)
        self.add_btn.pack(side=tk.RIGHT, padx=8)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X)

        # -- Scrollable content area --
        container = tk.Frame(self)
        container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(container, highlightthickness=0, bg="#ffffff")
        vscroll = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vscroll.set)

        vscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.inner_frame = tk.Frame(self.canvas, bg="#ffffff")
        self._window_id = self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")

        self.inner_frame.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        # Mouse wheel scrolling
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.refresh()

    def _on_inner_configure(self, _event: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfig(self._window_id, width=event.width)

    def _on_mousewheel(self, event: tk.Event) -> None:
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ------------------------------------------------------------------

    def refresh(self) -> None:
        # Clear inner frame
        for widget in self.inner_frame.winfo_children():
            widget.destroy()

        al = self.store.active_list

        # Update title & button state
        if al:
            self.list_title_label.config(text=al.name)
            self.add_btn.state(["!disabled"])
        else:
            self.list_title_label.config(text="")
            self.add_btn.state(["disabled"])
            self.total_label.config(text="Total: $0.00")
            tk.Label(
                self.inner_frame,
                text='No list selected.\nCreate a list using "My Lists" on the left.',
                fg="#888888", bg="#ffffff", font=("TkDefaultFont", 11),
                justify=tk.CENTER,
            ).pack(expand=True, pady=60)
            return

        if not al.items:
            self.total_label.config(text="Total: $0.00")
            tk.Label(
                self.inner_frame,
                text="No items yet.\nClick '+ Add Item' to get started.",
                fg="#888888", bg="#ffffff", font=("TkDefaultFont", 11),
                justify=tk.CENTER,
            ).pack(expand=True, pady=60)
            return

        # Compute total (unchecked only)
        total = sum(i.price * i.quantity for i in al.items if not i.checked)
        self.total_label.config(text=f"Total: ${total:,.2f}")

        # Render category groups
        grouped = al.get_items_by_category()
        for category, items in grouped.items():
            CategoryGroupFrame(
                self.inner_frame,
                category=category,
                items=items,
                store=self.store,
                on_change=self.refresh,
            ).pack(fill=tk.X, padx=12, pady=(8, 0))

    def _add_item(self) -> None:
        if self.store.active_list is None:
            return
        AddEditItemDialog(self, self.store, item=None, on_save=self.refresh)


# ---------------------------------------------------------------------------
# CategoryGroupFrame
# ---------------------------------------------------------------------------

class CategoryGroupFrame(tk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        category: str,
        items: list,
        store: DataStore,
        on_change: Callable[[], None],
    ) -> None:
        super().__init__(master, bg="#ffffff")

        # Category header
        header = tk.Frame(self, bg="#e8e8e8")
        header.pack(fill=tk.X)
        tk.Label(
            header, text=category.upper(),
            font=("TkDefaultFont", 9, "bold"),
            bg="#e8e8e8", fg="#555555",
            padx=8, pady=4, anchor="w",
        ).pack(fill=tk.X)

        # Item rows
        for item in items:
            ItemRowFrame(
                self,
                item=item,
                store=store,
                on_change=on_change,
            ).pack(fill=tk.X)
            ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X)


# ---------------------------------------------------------------------------
# ItemRowFrame
# ---------------------------------------------------------------------------

class ItemRowFrame(tk.Frame):
    def __init__(
        self,
        master: tk.Widget,
        item: Item,
        store: DataStore,
        on_change: Callable[[], None],
    ) -> None:
        super().__init__(master, bg="#ffffff")
        self.item = item
        self.store = store
        self.on_change = on_change

        # Checked state
        self._checked_var = tk.BooleanVar(value=item.checked)

        # Checkbox
        cb = ttk.Checkbutton(
            self, variable=self._checked_var, command=self._toggle_checked
        )
        cb.pack(side=tk.LEFT, padx=(6, 2), pady=4)

        # Name label — strikethrough + grey if checked
        name_font = ("TkDefaultFont", 10, "overstrike") if item.checked else ("TkDefaultFont", 10)
        name_fg = "#aaaaaa" if item.checked else "#1f1f1f"
        self.name_label = tk.Label(
            self, text=item.name, font=name_font, fg=name_fg,
            bg="#ffffff", anchor="w", width=22,
        )
        self.name_label.pack(side=tk.LEFT, padx=(2, 8))

        # Quantity + unit
        qty_text = f"{item.quantity:g} {item.unit}"
        tk.Label(
            self, text=qty_text, font=("TkDefaultFont", 10),
            fg="#555555", bg="#ffffff", anchor="w", width=12,
        ).pack(side=tk.LEFT, padx=4)

        # Price
        price_text = f"${item.price:,.2f}"
        tk.Label(
            self, text=price_text, font=("TkDefaultFont", 10),
            fg="#333333", bg="#ffffff", anchor="e", width=8,
        ).pack(side=tk.LEFT, padx=4)

        # Spacer
        tk.Label(self, bg="#ffffff").pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Edit / Delete buttons
        ttk.Button(self, text="Edit", width=6, command=self._edit).pack(side=tk.LEFT, padx=2, pady=4)
        ttk.Button(self, text="Delete", width=7, command=self._delete).pack(side=tk.LEFT, padx=(2, 8), pady=4)

    def _toggle_checked(self) -> None:
        self.item.checked = self._checked_var.get()
        self.on_change()

    def _edit(self) -> None:
        AddEditItemDialog(self, self.store, item=self.item, on_save=self.on_change)

    def _delete(self) -> None:
        if self.store.active_list:
            self.store.active_list.delete_item(self.item.id)
            self.on_change()


# ---------------------------------------------------------------------------
# AddEditItemDialog — modal dialog
# ---------------------------------------------------------------------------

class AddEditItemDialog(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Widget,
        store: DataStore,
        item: Optional[Item],
        on_save: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self.store = store
        self.item = item          # None → add mode
        self.on_save = on_save

        self.title("Edit Item" if item else "Add Item")
        self.resizable(False, False)
        self.grab_set()           # modal

        # Center over parent
        self.transient(parent)

        self._build_form()

        # Pre-fill in edit mode
        if item:
            self._name_var.set(item.name)
            self._qty_var.set(str(item.quantity))
            self._price_var.set(str(item.price))
            self._category_var.set(item.category)
            self._unit_var.set(item.unit)

        # Focus name field
        self._name_entry.focus_set()

    # ------------------------------------------------------------------

    def _build_form(self) -> None:
        pad = {"padx": 12, "pady": 4}

        form = tk.Frame(self)
        form.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        # -- Name --
        tk.Label(form, text="Name *", anchor="w").grid(row=0, column=0, sticky="w", **pad)
        self._name_var = tk.StringVar()
        self._name_entry = ttk.Entry(form, textvariable=self._name_var, width=30)
        self._name_entry.grid(row=0, column=1, columnspan=2, sticky="ew", **pad)

        # -- Category --
        tk.Label(form, text="Category *", anchor="w").grid(row=1, column=0, sticky="w", **pad)
        self._category_var = tk.StringVar(value=DEFAULT_CATEGORIES[0])
        self._cat_combo = ttk.Combobox(
            form, textvariable=self._category_var,
            values=self._all_categories(), state="readonly", width=20,
        )
        self._cat_combo.grid(row=1, column=1, sticky="ew", **pad)
        ttk.Button(form, text="+ Custom", command=self._add_custom_category, width=9).grid(
            row=1, column=2, sticky="w", padx=(0, 12), pady=4
        )

        # -- Quantity --
        tk.Label(form, text="Quantity *", anchor="w").grid(row=2, column=0, sticky="w", **pad)
        self._qty_var = tk.StringVar(value="1")
        ttk.Entry(form, textvariable=self._qty_var, width=10).grid(
            row=2, column=1, sticky="w", **pad
        )

        # -- Unit --
        tk.Label(form, text="Unit *", anchor="w").grid(row=3, column=0, sticky="w", **pad)
        self._unit_var = tk.StringVar(value=DEFAULT_UNITS[0])
        ttk.Combobox(
            form, textvariable=self._unit_var,
            values=DEFAULT_UNITS, state="readonly", width=12,
        ).grid(row=3, column=1, sticky="w", **pad)

        # -- Price --
        tk.Label(form, text="Price ($) *", anchor="w").grid(row=4, column=0, sticky="w", **pad)
        self._price_var = tk.StringVar(value="0.00")
        ttk.Entry(form, textvariable=self._price_var, width=10).grid(
            row=4, column=1, sticky="w", **pad
        )

        form.columnconfigure(1, weight=1)

        # -- Buttons --
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=16, pady=(0, 12))
        ttk.Button(btn_frame, text="Save", command=self._save).pack(side=tk.RIGHT, padx=4)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)

    # ------------------------------------------------------------------

    def _all_categories(self) -> list:
        return DEFAULT_CATEGORIES + self.store.custom_categories

    def _add_custom_category(self) -> None:
        name = simpledialog.askstring("Custom Category", "Category name:", parent=self)
        if not name or not name.strip():
            return
        name = name.strip()
        if name not in self.store.custom_categories and name not in DEFAULT_CATEGORIES:
            self.store.custom_categories.append(name)
        self._cat_combo.config(values=self._all_categories())
        self._category_var.set(name)

    def _save(self) -> None:
        # Validate name
        name = self._name_var.get().strip()
        if not name:
            messagebox.showerror("Validation", "Name must not be empty.", parent=self)
            return

        # Validate quantity
        try:
            quantity = float(self._qty_var.get())
            if quantity < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation", "Quantity must be a non-negative number.", parent=self)
            return

        # Validate price
        try:
            price = float(self._price_var.get())
            if price < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation", "Price must be a non-negative number.", parent=self)
            return

        category = self._category_var.get()
        unit = self._unit_var.get()

        if self.item is None:
            # Add mode
            self.store.active_list.add_item(name, price, quantity, unit, category)
        else:
            # Edit mode — update fields in-place
            self.item.name = name
            self.item.price = price
            self.item.quantity = quantity
            self.item.unit = unit
            self.item.category = category

        self.on_save()
        self.destroy()
