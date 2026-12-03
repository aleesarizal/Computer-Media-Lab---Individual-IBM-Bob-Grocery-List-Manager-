# Grocery List Manager — Plan

## Overview

Build a desktop Grocery List Manager using **Python + Tkinter** (no external dependencies).  
The app supports **multiple named grocery lists** that the user can create and switch between.  
Each list contains **items** with a name, price, quantity, unit, and category.  
Users can **add, edit, check off, and delete** items.  
Items are displayed **grouped by category**, with checked-off items shown struck-through/greyed out.  
Data is **in-memory only** — no persistence between sessions.

---

## File Structure

```
Grocery List Manager/
├── main.py          # Entry point — creates the Tk root and launches GroceryApp
├── models.py        # Pure data classes: Item, GroceryList, DataStore
└── app.py           # All Tkinter UI: GroceryApp, ListManagerFrame, GroceryListFrame,
                     #   CategoryGroupFrame, ItemRowFrame, AddEditItemDialog
```

---

## Sub-Tasks

---

### Sub-Task 1 — Data Models (`models.py`)

**Intent**  
Define the in-memory data model that the UI will read and mutate. Keeping models separate from UI makes each layer independently testable and easy to reason about.

**Expected Outcomes**
- `Item` dataclass holds: `id` (uuid), `name`, `price` (float), `quantity` (float), `unit` (str), `category` (str), `checked` (bool)
- `GroceryList` holds: `name` (str), `items` (list of Item), and CRUD methods: `add_item`, `update_item`, `delete_item`, `get_items_by_category`
- `DataStore` holds: `lists` (list of GroceryList), `active_list` reference, `custom_categories` (list of str), and methods: `add_list`, `rename_list`, `delete_list`, `set_active`
- Predefined constants: `DEFAULT_CATEGORIES`, `DEFAULT_UNITS`

**Todo List**
1. Create `models.py`
2. Define `DEFAULT_UNITS` list: `each`, `lbs`, `oz`, `kg`, `dozen`, `cans`, `boxes`, `bags`, `liters`, `gallons`, `packs`
3. Define `DEFAULT_CATEGORIES` list: `Produce`, `Dairy`, `Frozen`, `Meat & Seafood`, `Bakery`, `Pantry`, `Beverages`, `Snacks`, `Household`, `Other`
4. Define `Item` dataclass with fields: `id`, `name`, `price`, `quantity`, `unit`, `category`, `checked`
5. Define `GroceryList` class with CRUD methods and `get_items_by_category` grouping method
6. Define `DataStore` class with list management methods and `custom_categories` support

**Relevant Context**
- No external dependencies — use only `dataclasses`, `uuid`, and `typing` from stdlib
- `get_items_by_category` should return a dict mapping category name → list of Items, ordered so default categories come before custom ones

**Status:** `[x] done`

---

### Sub-Task 2 — Application Entry Point (`main.py`)

**Intent**  
Create the minimal entry point that bootstraps Tkinter, instantiates `DataStore`, and launches the main application window.

**Expected Outcomes**
- Running `python main.py` opens the application window
- Window title is "Grocery List Manager"
- Window has a sensible minimum size (e.g. 900×600)
- `DataStore` is instantiated and passed into `GroceryApp`

**Todo List**
1. Create `main.py`
2. Instantiate `tk.Tk()`, set title and minimum size
3. Instantiate `DataStore`
4. Instantiate `GroceryApp(root, store)` from `app.py`
5. Call `root.mainloop()`

**Relevant Context**
- `GroceryApp` will be defined in `app.py` (Sub-Task 3)
- Keep this file minimal — no UI logic here

**Status:** `[x] done`

---

### Sub-Task 3 — Main App Shell & Layout (`app.py` — GroceryApp)

**Intent**  
Build the top-level `GroceryApp` frame that divides the window into a left sidebar (list manager) and a right main panel (active list view), and wires them together.

**Expected Outcomes**
- Left sidebar (`ListManagerFrame`) is ~220px wide, right main panel (`GroceryListFrame`) fills remaining space
- Switching lists in the sidebar refreshes the main panel
- Both panels are defined as separate classes in `app.py`
- `GroceryApp` holds a reference to `DataStore` and passes it down to child frames

**Todo List**
1. In `app.py`, define `GroceryApp(tk.Frame)` — sets up the two-panel layout using `grid` or `pack`
2. Instantiate `ListManagerFrame` on the left and `GroceryListFrame` on the right
3. Wire a `on_list_changed` callback so `ListManagerFrame` can tell `GroceryListFrame` to refresh

**Relevant Context**
- Use `ttk` widgets where possible for a cleaner default appearance
- `ListManagerFrame` is built in Sub-Task 4; `GroceryListFrame` is built in Sub-Task 5

**Status:** `[x] done`

---

### Sub-Task 4 — List Manager Sidebar (`app.py` — ListManagerFrame)

**Intent**  
Build the sidebar that lets users create, switch between, rename, and delete named grocery lists.

**Expected Outcomes**
- Displays all list names in a scrollable `Listbox`
- "New List" button opens an inline prompt for a list name, creates it in `DataStore`, and selects it
- "Rename" button opens an inline prompt pre-filled with the current name and updates it
- "Delete" button removes the selected list from `DataStore` (with confirmation if the list has items); if no lists remain, the main panel shows an empty state
- Selecting a list in the `Listbox` calls `on_list_changed` to update the main panel

**Todo List**
1. Define `ListManagerFrame(tk.Frame)` in `app.py`
2. Add a `ttk.Label` header "My Lists"
3. Add a `tk.Listbox` with a scrollbar showing all list names; bind `<<ListboxSelect>>` to trigger `on_list_changed`
4. Add "New List", "Rename", and "Delete" buttons below the listbox
5. Implement `_new_list`: prompt for a name via `simpledialog.askstring`, add to `DataStore`, refresh listbox, select new list
6. Implement `_rename_list`: prompt pre-filled with current name, update `DataStore`, refresh listbox
7. Implement `_delete_list`: confirm if list has items, delete from `DataStore`, refresh listbox, notify main panel
8. Implement `refresh()` to repopulate the listbox from `DataStore.lists` and re-select the active list

**Relevant Context**
- Use `tkinter.simpledialog.askstring` for name prompts (stdlib, no extra install)
- Use `tkinter.messagebox.askyesno` for delete confirmation
- `DataStore.set_active(list)` should be called when selection changes

**Status:** `[x] done`

---

### Sub-Task 5 — Grocery List Main Panel (`app.py` — GroceryListFrame)

**Intent**  
Build the main panel that displays the active list's items grouped by category, and hosts the toolbar with the "Add Item" button and a total price summary.

**Expected Outcomes**
- Shows a toolbar at the top with an "Add Item" button and a running total (sum of price × quantity for unchecked items)
- Shows an empty-state message when no list is active or the list has no items
- Calls `GroceryList.get_items_by_category()` and renders one `CategoryGroupFrame` per non-empty category
- Has a `refresh()` method that fully redraws the item area (called after any add/edit/delete/check action)

**Todo List**
1. Define `GroceryListFrame(tk.Frame)` in `app.py`
2. Build the top toolbar: "Add Item" button (opens `AddEditItemDialog`) + total price label on the right
3. Build a scrollable content area (use `tk.Canvas` + inner `tk.Frame` with a `Scrollbar`) for category groups
4. Implement `refresh()`: clear the content area, re-query `DataStore.active_list`, compute total, render `CategoryGroupFrame` for each category with items
5. Show an empty-state label ("No items yet. Click 'Add Item' to get started.") when the list is empty

**Relevant Context**
- The scrollable canvas pattern: create a `Canvas`, place an inner `Frame` on it via `create_window`, bind `<Configure>` to update the scroll region
- Total price calculation: `sum(item.price * item.quantity for item in items if not item.checked)`

**Status:** `[x] done`

---

### Sub-Task 6 — Category Group & Item Row (`app.py` — CategoryGroupFrame, ItemRowFrame)

**Intent**  
Build the visual components that display items grouped by category headers, with per-item action controls.

**Expected Outcomes**
- `CategoryGroupFrame` renders a bold category header label followed by one `ItemRowFrame` per item in that category
- `ItemRowFrame` displays: checkbox (checked state), item name, quantity + unit, price, and Edit / Delete buttons
- Checked items appear greyed-out with strikethrough text on the name
- Clicking the checkbox toggles `item.checked` and triggers a panel refresh
- Clicking "Edit" opens `AddEditItemDialog` pre-filled with the item's data
- Clicking "Delete" removes the item from the list and triggers a refresh

**Todo List**
1. Define `CategoryGroupFrame(tk.Frame)` — renders header label + one `ItemRowFrame` per item
2. Define `ItemRowFrame(tk.Frame)` — lays out all item fields and action buttons in a single row
3. Use a `tk.BooleanVar` bound to a `ttk.Checkbutton` for the checked state; on toggle, update `item.checked` and call `on_change`
4. Apply grey foreground + strikethrough font to the name label when `item.checked` is True
5. "Edit" button opens `AddEditItemDialog(parent, store, item=item, on_save=on_change)`
6. "Delete" button calls `active_list.delete_item(item.id)` then `on_change()`
7. Pass an `on_change` callback (which is `GroceryListFrame.refresh`) down from `GroceryListFrame` → `CategoryGroupFrame` → `ItemRowFrame`

**Relevant Context**
- Tkinter strikethrough: use `font=("TkDefaultFont", 10, "overstrike")` on the name label
- Grey text: `foreground="grey"` on the label
- Avoid storing widget references across refreshes — `refresh()` destroys and recreates all category/item widgets each time

**Status:** `[x] done`

---

### Sub-Task 7 — Add / Edit Item Dialog (`app.py` — AddEditItemDialog)

**Intent**  
Build a modal dialog used for both adding new items and editing existing ones. When editing, all fields are pre-filled with the item's current values.

**Expected Outcomes**
- Modal `tk.Toplevel` window titled "Add Item" or "Edit Item" depending on context
- Fields: Name (Entry), Category (Combobox — default + custom categories), Quantity (Entry, numeric), Unit (Combobox — predefined units), Price (Entry, numeric)
- "Add Custom Category" button next to the Category combobox adds a new entry to `DataStore.custom_categories` and selects it
- Validation: name must not be empty; quantity and price must be non-negative numbers
- On "Save": creates a new `Item` (add mode) or updates the existing `Item` fields (edit mode), calls `on_save()`, closes dialog
- On "Cancel": closes dialog without changes

**Todo List**
1. Define `AddEditItemDialog(tk.Toplevel)` accepting `parent`, `store`, optional `item` (None = add mode), and `on_save` callback
2. Build the form layout with labeled rows for each field
3. Populate the Category `ttk.Combobox` with `DEFAULT_CATEGORIES + store.custom_categories`
4. Populate the Unit `ttk.Combobox` with `DEFAULT_UNITS`
5. If `item` is provided (edit mode), pre-fill all fields and set title to "Edit Item"
6. Implement "Add Custom Category" button: prompt for name, add to `store.custom_categories`, refresh combobox values, select new category
7. Implement form validation on Save — show `messagebox.showerror` for invalid input
8. On valid Save: in add mode call `store.active_list.add_item(...)`, in edit mode update `item` fields directly; then call `on_save()` and `self.destroy()`

**Relevant Context**
- Use `self.grab_set()` on the Toplevel to make it modal
- `ttk.Combobox` with `state="readonly"` prevents freeform typing for unit; category should allow readonly selection but custom addition via the button
- Price field should accept `0` (free item) but reject negative values

**Status:** `[x] done`

---

## Implementation Order

```
Sub-Task 1 (models.py)
    → Sub-Task 2 (main.py)
    → Sub-Task 3 (app.py shell)
        → Sub-Task 4 (sidebar)
        → Sub-Task 5 (main panel)
            → Sub-Task 6 (category + item rows)
            → Sub-Task 7 (add/edit dialog)
```
