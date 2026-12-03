# How to Run the Grocery List Manager

## Step 1 — Verify Python is installed

Open a terminal (Command Prompt, PowerShell, or Terminal) and run:

```bash
python --version
```

You need **Python 3.7 or later**. If you see something like `Python 3.11.2`, you're good. If not, download Python from [python.org](https://www.python.org/downloads/) and install it.

> **Windows tip:** During installation, make sure to check **"Add Python to PATH"**.

---

## Step 2 — Verify Tkinter is available

Tkinter ships with Python, but on some Linux systems it must be installed separately. Run:

```bash
python -m tkinter
```

A small test window should pop up. If it does, Tkinter is ready. Close it and move on.

> **Linux only (if the command fails):**
> ```bash
> sudo apt install python3-tk        # Debian/Ubuntu
> sudo dnf install python3-tkinter   # Fedora
> ```

---

## Step 3 — Navigate to the project folder

In your terminal, change directory to the project folder:

```bash
cd "C:\Users\User\OneDrive\Desktop\Computer & Media Lab\Grocery List Manager"
```

Confirm all three files are present:

```bash
dir       # Windows
ls        # macOS / Linux
```

You should see: `main.py`, `models.py`, `app.py`

---

## Step 4 — Run the application

```bash
python main.py
```

The **Grocery List Manager** window (900 × 600 minimum) will open immediately. No installation or `pip install` is required — there are no third-party dependencies.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `python: command not found` | Use `python3 main.py` instead, or re-install Python with PATH enabled |
| `ModuleNotFoundError: No module named 'tkinter'` | Install Tkinter (see Step 2) |
| `ModuleNotFoundError: No module named 'models'` | Make sure you are running the command **from inside** the project folder (Step 3) |
| Window opens but is blank | Resize the window slightly — this triggers Tkinter to redraw |
