# Grocery List Manager

A lightweight desktop application for managing grocery lists, built with **Python** and **Tkinter**. No third-party dependencies — runs on any machine with Python 3.7+.

---

## Features

- **Multiple named lists** — create, rename, and delete as many grocery lists as you need; switch between them instantly from the sidebar
- **Add items** — give each item a name, category, quantity, unit, and price
- **Edit items** — update any detail of an existing item at any time
- **Check off items** — mark items as collected; checked items appear struck-through and greyed out, and are excluded from the running total
- **Delete items** — remove individual items from the list
- **Category grouping** — items are automatically grouped under their category headers (Produce, Dairy, Frozen, etc.)
- **Custom categories** — add your own categories on the fly from the Add/Edit dialog
- **Running total** — the toolbar shows a live price total (quantity × price) for all unchecked items

---

## Requirements

| Requirement | Version |
|-------------|---------|
| Python      | 3.7 or later |
| Tkinter     | Included with Python (stdlib) |

No `pip install` needed. All dependencies are part of the Python standard library.

---

## Getting Started

### 1. Clone or download the project

```
Grocery List Manager/
├── main.py      ← entry point
├── models.py    ← data models
├── app.py       ← all UI code
└── README.md
```

### 2. Run the application

```bash
python main.py
```

The application window will open at a minimum size of 900 × 600.

---

## How to Use

### Creating a List

1. Click **+ New List** in the left sidebar.
2. Enter a name in the prompt and click OK.
3. The new list is created and selected automatically.

### Switching Between Lists

Click any list name in the sidebar to make it the active list. The main panel updates immediately.

### Renaming a List

1. Select the list in the sidebar.
2. Click **Rename**.
3. Edit the name in the prompt and click OK.

### Deleting a List

1. Select the list in the sidebar.
2. Click **Delete**.
3. If the list contains items, you will be asked to confirm before deletion.

---

### Adding an Item

1. Select the target list from the sidebar.
2. Click **+ Add Item** in the toolbar.
3. Fill in the form:

| Field    | Description |
|----------|-------------|
| Name     | Item name (required) |
| Category | Choose from the predefined list or add a custom one |
| Quantity | Numeric amount (e.g. `2`, `0.5`) |
| Unit     | Select a unit from the dropdown |
| Price    | Price per unit in dollars (e.g. `1.99`) |

4. Click **Save** to add the item.

### Editing an Item

Click the **Edit** button on any item row. The Add/Edit dialog opens pre-filled with the item's current values. Make your changes and click **Save**.

### Checking Off an Item

Click the **checkbox** on the left of any item row to toggle its checked state. Checked items are:
- Struck through with grey text
- Excluded from the running total in the toolbar

Click the checkbox again to uncheck the item.

### Deleting an Item

Click the **Delete** button on any item row to remove it immediately.

---

## Predefined Categories

Items are displayed grouped under these categories (in order):

| Category        |
|-----------------|
| Produce         |
| Dairy           |
| Frozen          |
| Meat & Seafood  |
| Bakery          |
| Pantry          |
| Beverages       |
| Snacks          |
| Household       |
| Other           |

Custom categories you create appear after the predefined ones.

---

## Predefined Units

The unit dropdown includes:

`each` · `lbs` · `oz` · `kg` · `dozen` · `cans` · `boxes` · `bags` · `liters` · `gallons` · `packs`

---

## Project Structure

```
Grocery List Manager/
├── main.py
│   └── Entry point. Creates the Tk root window (900×600 minimum),
│       instantiates DataStore, and launches GroceryApp.
│
├── models.py
│   ├── Item            — dataclass: id, name, price, quantity, unit, category, checked
│   ├── GroceryList     — holds a list of Items; add/update/delete/group-by-category
│   ├── DataStore       — holds all GroceryLists and the active list reference;
│   │                     add/rename/delete/set-active list; custom_categories list
│   ├── DEFAULT_UNITS   — list of 11 predefined unit strings
│   └── DEFAULT_CATEGORIES — list of 10 predefined category strings
│
└── app.py
    ├── GroceryApp          — root tk.Frame; two-panel layout (sidebar + main panel)
    ├── ListManagerFrame    — left sidebar; list CRUD and selection
    ├── GroceryListFrame    — right main panel; scrollable category view + toolbar
    ├── CategoryGroupFrame  — one category header + its item rows
    ├── ItemRowFrame        — single item row: checkbox, name, qty/unit, price, Edit/Delete
    └── AddEditItemDialog   — modal Toplevel form for adding or editing an item
```

---

## Data & Persistence

All data is **in-memory only**. Lists and items are not saved to disk and will be lost when the application is closed. This is by design for simplicity.

---

## Notes

- The running total in the toolbar reflects only **unchecked** items.
- Deleting a list that is currently active will automatically activate the next available list (or show an empty state if no lists remain).
- Custom categories added during a session are shared across all lists in that session.
