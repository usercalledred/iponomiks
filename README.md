# Title

# **IPONOMIKS: Student Budget and Expense Tracker System**

---

# Description

IPONOMIKS is a desktop application that helps students plan a monthly budget and record their expenses. The user creates a tracker (a name, a month, and a budget), adds dated expenses under categories, and the system shows how much has been spent, how much is left, and whether the student is still on track. Trackers can be saved, reopened, edited, and deleted, and individual expenses can be added, edited, and deleted.

**Problem addressed:** Students usually live on a fixed allowance and lose track of small daily spending such as food, fare, and mobile load. Many run out of money before the month ends because they have no simple way to see where it went. IPONOMIKS gives them a simple, offline tool that shows their spending clearly and warns them before they go over budget.

---

# Objectives

- To let students set a monthly budget and record dated expenses by category.
- To show the remaining budget and a clear status (safe, warning, or over budget) with a color-coded progress bar.
- To summarize spending by category so students can see where their money goes.


---

# Features

| Feature | Description |
|---|---|
| Main menu | Entry screen with **Start Tracking**, **Load Trackers**, and **Exit**, with an animated glowing title. |
| Create tracker | Enter a tracker name, month, year, and budget. The year starts as the current year and can be changed (2000 to 2100). Missing or invalid values are rejected with a message. The month must be recognizable (for example `December 2026`, `Dec 2026`, `2026-12`, or just `December` with the year box) and is stored in a standard form. |
| Add expense | Choose a category, type an optional description, an amount, and a date. The list, totals, and status update immediately. |
| Edit expense | Double-click an expense (or select it and press Enter or **EDIT SELECTED**). The form switches to edit mode with an **UPDATE EXPENSE** button; **CANCEL EDIT** or Esc backs out. |
| Delete expenses | Remove the selected expense(s) (multi-select supported), or **Clear All** after a confirmation. |
| Expense dates | Every expense has a date that must fall inside the tracker's month. Type a full date (`2026-12-07`) or just the day number (`7`). The default is today, or the 1st if the tracker is for another month. |
| Budget progress bar | A bar across the top shows the amount spent against the budget, colored green, orange, or red by status. |
| Budget status | **Safe** below 75% of the budget, **Warning** from 75%, **Over budget** above 100%, each with a message. A pop-up warns the moment spending goes over the budget. |
| Summary panel | Budget, spent, remaining, percent used, number of entries, average expense, highest expense, top category, and a bar for each category with its share of spending. |
| Save | Saves the tracker and its expenses to the database (**SAVE** button or **Ctrl+S**). Only the expenses that were added, edited, or removed since the last save are written. The dashboard shows `[SAVED]` or `[UNSAVED]`. |
| Unsaved changes prompt | Leaving the dashboard with unsaved changes asks whether to save first. |
| Load trackers | Lists all saved trackers with their month, budget, amount spent, status message, and date created. |
| Open tracker | Reopens a saved tracker with all of its expenses (button, double-click, or Enter). |
| Edit tracker | Changes a saved tracker's name, month, or budget. Warns if the new budget is lower than what was already spent. Changing the month moves the tracker's expenses into the new month (same day number, or the last day of the month if it does not exist). |
| Delete tracker | Deletes a saved tracker and its expenses after a confirmation. |
| Keyboard shortcuts | Enter = move through the form and add, Double-click = edit expense, Delete = remove selected, Esc = cancel edit, Ctrl+S = save, Up/Down/Enter/Delete/Esc on the load screen. |
| Input validation | Amounts must be positive numbers (max 10,000,000), categories must come from the list, descriptions are limited to 40 characters, and dates must be valid and inside the tracker's month. |
| Expense categories | Food, Transportation, School Supplies, Tuition & Fees, Boarding / Rent, Load & Internet, Utilities, Health, Entertainment, Shopping, Savings, Others. Stored in the `categories` table. |

---

# Technologies Used

- **Programming language:** Python 3.13
- **GUI framework:** Tkinter (included with Python), including `ttk` widgets (`Treeview`, `Combobox`, `Scrollbar`)
- **Database:** SQLite (`sqlite3` module, included with Python)
- **Other libraries and tools:**
  - [Pillow](https://pypi.org/project/pillow/) for image handling (backgrounds, blur, glass effects, glowing text)
  - `dataclasses`, `datetime`, `decimal`, `pathlib`, `contextlib`, and `os` from the Python standard library
  - dbdiagram.io for the ERD
  - Git and GitHub for version control

---

# Project Structure

```
iponomiks/
├── main.py
├── backgrounds/
│   ├── mainmenubg.jpg
│   ├── trackerbg.jpg
│   └── loadbg.png
├── database/
│   ├── __init__.py
│   ├── database.py
│   └── iponomiks.db
├── docs/
│   ├── iponomiks_erd.png
│   └── schema.sql
├── services/
│   ├── __init__.py
│   └── tracker_service.py
├── logic/
│   ├── budget.py
│   ├── expenses.py
│   ├── summary.py
│   └── validation.py
├── screenshots/
└── ui/
    ├── maindashboard.py
    ├── start.py
    ├── dashboard.py
    ├── load.py
    └── widgets.py
```

**Purpose of each folder:**

- `ui/` holds everything the user sees and interacts with. It contains no business rules and no SQL; it talks only to `services/` (and to `logic/` for validation and summaries).
- `services/` sits between the UI and the database. It does the aggregation (totals, over-budget count, category totals), turns expense changes into database rows, and passes database errors up to the UI.
- `logic/` holds the rules of the system (validation, budget status, summary, tracking of unsaved expense changes). It contains no GUI code and no SQL.
- `database/` holds all SQL and the stored data. No other file writes SQL, and only `services/` imports it.
- `docs/` holds the ERD and a reference copy of the schema.
- `backgrounds/` holds the images used by the screens.
- `main.py` starts the app and decides which window opens next.

---

# Installation and Setup

**Requirements:** Windows (the font handling is Windows-oriented), Python 3.10 or newer, and Git.

1. Clone the repository:
```bash
   git clone https://github.com/usercalledred/iponomiks.git
   cd iponomiks
```
2. (Optional) Create a virtual environment:
```bash
   python -m venv venv
   venv\Scripts\activate
```
3. Install the dependency:
```bash
   pip install pillow
```
4. (Optional) For the custom look, place `MINECRAFT.TTF` in a folder named `fonts/` in the project root. If it isn't found, the app prints a warning and falls back to Arial.
5. Run the application from the project root:
```bash
   python main.py
```

The database file and tables are created automatically on the first run. A database from an earlier version of the app (the old two-table layout) is converted automatically, keeping all trackers and expenses.

**Dependencies:** Pillow (`pip install pillow`). Tkinter and SQLite come with Python.

---

# How to Use the System

1. Launch the app with `python main.py`. It opens in fullscreen mode.
2. Click **START TRACKING**.
3. Enter the **tracker name**, **month** (for example `December`), **year** (already set to the current year), and **budget**, then click **PROCEED** (or press Enter).
4. On the dashboard, choose a **category**, type a **description** (optional), type the **amount**, check the **date**, and click **ADD EXPENSE** (or press Enter).
5. Watch the progress bar, the expense list, and the summary update. The status turns orange at 75% of the budget and red when over budget.
6. To change an expense, double-click it (or select it and click **EDIT SELECTED**), change the fields, and click **UPDATE EXPENSE**. Press Esc or **CANCEL EDIT** to back out.
7. To remove expenses, select one or more rows and click **DELETE SELECTED** (or press Delete). **CLEAR ALL** removes everything after a confirmation.
8. Click **SAVE** (or press Ctrl+S) to store the tracker. The label changes from `[UNSAVED]` to `[SAVED]`.
9. Click **BACK** to return. If there are unsaved changes, the app asks whether to save first. **EXIT** closes the whole application.
10. From the main menu, click **LOAD TRACKERS** to see the saved trackers.
11. Select a tracker, then:
    - **OPEN TRACKER** (or double-click, or Enter) to open it on the dashboard,
    - **EDIT TRACKER** to change its name, month, or budget,
    - **DELETE** to remove it and its expenses (after a confirmation).

---

# OOP Implementation

## Important classes and objects

| Class | File | Role |
|---|---|---|
| `App` | `main.py` | Creates the root window and connects the screens |
| `MainDashboard` | `ui/maindashboard.py` | Main menu screen with the overview of saved trackers |
| `ImageBackground` | `ui/maindashboard.py` | Loads and scales a background image |
| `GlassButton`, `GlowTextRenderer` | `ui/maindashboard.py` | Glass-effect buttons and glowing text |
| `TrackerWindow` | `ui/start.py` | Create Tracker window |
| `TrackerDashboard` | `ui/dashboard.py` | Dashboard window (form, list, summary, bar, add and edit of expenses) |
| `Theme`, `MinecraftButton` | `ui/dashboard.py` | Color constants and the styled button |
| `LoadTrackerWindow` | `ui/load.py` | Saved trackers window |
| `TrackerList` | `ui/load.py` | Custom scrollable, selectable list of trackers |
| `EditTrackerDialog` | `ui/load.py` | Dialog for editing a saved tracker |
| `GlassPanel`, `FontLoader` | `ui/widgets.py` | Reusable panel and font loader |
| `Budget`, `BudgetStatus` | `logic/budget.py` | Budget rules and status values |
| `ExpenseItem`, `ExpenseLog` | `logic/expenses.py` | One expense (with its date and database id), and the list of expenses of a tracker, which remembers what changed since the last save |
| `Summary` | `logic/summary.py` | Result object returned by `build_summary` |
| `ValidationError` | `logic/validation.py` | Custom exception for invalid input |

## Where the OOP concepts are applied

- **Encapsulation:**
  - `ExpenseLog` keeps its list in the internal `_items` attribute and a snapshot of the saved state in `_baseline`. Other code changes it only through `add()`, `update()`, `remove()`, and `clear()`, reads it through the `items` property (which returns a copy), and asks what to write through `changes()` and `commit()`. Validation happens inside `add()` and `update()`.
  - `TrackerList` keeps `_trackers`, `_order`, `_selected_id`, and `_offset` internal, and exposes a read-only `selected` property plus `select()`, `move_selection()`, and `set_trackers()`.
  - `Budget` keeps the budget total and the rules (remaining, percent used, status, message) together in one object.
  - `ExpenseItem` is a frozen dataclass, so its values cannot be changed after creation; an edit creates a replacement with `dataclasses.replace()`.
  - `database.py` hides its helpers (`_read()`, `_write()`, `_insert_expenses()`, `_category_id()`) and the money and month conversions behind public functions.
- **Inheritance:**
  - `TrackerWindow`, `TrackerDashboard`, `LoadTrackerWindow`, and `EditTrackerDialog` inherit from `tk.Toplevel`.
  - `MinecraftButton` inherits from `tk.Button`, and `TrackerList` inherits from `tk.Canvas`.
  - `ValidationError` inherits from `ValueError` and adds a `field` attribute.
  - Each class calls `super().__init__()` to set up the parent part first.
- **Polymorphism:**
  - `App` stores its windows and calls `.destroy()` on them without caring which type they are. All of them are `tk.Toplevel` objects, so they respond to the same methods.
  - `ValidationError` can be caught as a `ValueError`.
  - Screens accept any function as `on_close`, `on_proceed`, `on_open`, or `on_exit`, and `build_summary(budget, log)` works with any objects that provide the expected methods (duck typing).
- **Composition and abstraction:** Screens are built by combining smaller objects. For example, `TrackerDashboard` uses a `Budget`, an `ExpenseLog`, a `Summary`, `GlassButton`s, and `MinecraftButton`s. `App` hides the screen flow from the screens themselves.

---

# Database

## Entity Relationship Diagram (ERD)

![ERD](screenshots/iponomiks_erd.png)

The design has three entities: **categories**, **trackers**, and **expenses**. The relationships are:

- **trackers 1 : N expenses**. One tracker has many expenses; each expense belongs to exactly one tracker. Deleting a tracker deletes its expenses (`ON DELETE CASCADE`).
- **categories 1 : N expenses**. One category is used by many expenses; each expense has exactly one category. A category cannot be deleted while expenses use it (`ON DELETE RESTRICT`).

A reference copy of the schema is in `docs/schema.sql`. The application creates the same tables itself in `database/database.py`.

## Structure

SQLite database file: `database/iponomiks.db`.

**Table `categories`**

| Column | Type | Notes |
|---|---|---|
| category_id | INTEGER | Primary key, auto-increment |
| name | TEXT | Not null, unique |

**Table `trackers`**

| Column | Type | Notes |
|---|---|---|
| tracker_id | INTEGER | Primary key, auto-increment |
| name | TEXT | Not null |
| month_start | DATE | Not null, first day of the month (for example `2026-12-01`), checked with a `CHECK` pattern |
| budget_centavos | INTEGER | Not null, `CHECK(budget_centavos > 0)` |
| created_at | TIMESTAMP | Not null, defaults to the current time |
| updated_at | TIMESTAMP | Not null, set to the current time whenever the tracker or its expenses change |

**Table `expenses`**

| Column | Type | Notes |
|---|---|---|
| expense_id | INTEGER | Primary key, auto-increment |
| tracker_id | INTEGER | Not null, foreign key to `trackers(tracker_id)`, `ON DELETE CASCADE` |
| category_id | INTEGER | Not null, foreign key to `categories(category_id)`, `ON DELETE RESTRICT` |
| description | TEXT | Optional, at most 40 characters (`CHECK`) |
| amount_centavos | INTEGER | Not null, `CHECK(amount_centavos > 0)` |
| expense_date | DATE | Not null, inside the tracker's month (enforced in `logic/validation.py`) |
| created_at | TIMESTAMP | Not null, defaults to the current time |
| updated_at | TIMESTAMP | Not null, set to the current time whenever the expense is edited |

**Indexes:** `idx_expenses_tracker` on `expenses(tracker_id)`, `idx_expenses_category` on `expenses(category_id)`, and `idx_expenses_tracker_date` on `expenses(tracker_id, expense_date)`. Foreign keys are enabled with `PRAGMA foreign_keys = ON`. The `CHECK` constraints make SQLite itself reject a budget or amount of zero or less, a badly formed month, or an over-long description, even if the validation in `logic/` is ever bypassed.

## Relational design principles

- **First normal form (1NF):** every column holds a single value, every table has a primary key, and there are no repeating groups. Expenses are rows of their own, not a list stored inside a tracker.
- **Second normal form (2NF):** every table has a single-column primary key, so no non-key column can depend on only part of a key.
- **Third normal form (3NF):** every non-key column depends only on its table's primary key and on nothing else. The category name is stored once in `categories` and referenced by `category_id`, so renaming a category is one update and a typo cannot create a second spelling. A tracker's name, month, and budget are stored only in `trackers`, never repeated in `expenses`. Derived values (spent, remaining, percent used, category totals) are calculated by queries and never stored, so they cannot go out of date.
- **Money as integers:** amounts and budgets are stored as whole centavos (`INTEGER`), because floating-point numbers are not exact for currency. The app converts to and from pesos in `database/database.py` using `Decimal`, so the rest of the code keeps working in pesos.
- **Real dates:** the month is stored as the first day of the month (`DATE`) and each expense has an `expense_date`, so the data can be sorted, filtered, and reported by month, week, or day.
- **Timestamps:** `created_at` and `updated_at` record when a row was added and last changed.

## Database operations and where the app uses them

| Operation | Function | Used by | Description |
|---|---|---|---|
| Setup | `init_db()` | App start | Creates the tables, indexes, and the category list; upgrades an old database once |
| Create | `save_tracker()` | Dashboard **SAVE** (new tracker) | Inserts a tracker and all its expenses in one transaction and returns the new ids |
| Create, Update, Delete | `apply_expense_changes()` | Dashboard **SAVE** (existing tracker) | In one transaction, inserts the new expenses, updates the edited ones, and deletes the removed ones. Untouched expenses are not rewritten and keep their ids |
| Read | `get_tracker_overview()` | Load screen and main menu overview | Lists trackers with total spent and expense count (LEFT JOIN + GROUP BY) |
| Read | `get_tracker()` | Service `load_tracker()` when opening a saved tracker | Fetches one tracker by id |
| Read | `get_tracker_expenses()` | Service `load_tracker()` when opening a saved tracker | Fetches the expenses of one tracker with their category names and dates (JOIN) |
| Read | `get_category_totals()` | Main menu overview (via the service) | Total spent per category across all trackers (JOIN + GROUP BY) |
| Read | `get_categories()` | Available for building the category list | Category names in order |
| Update | `update_tracker_details()` | Load screen **EDIT TRACKER** | Updates the name, month, and budget; if the month changed, moves the tracker's expenses into the new month |
| Delete | `delete_tracker()` | Load screen **DELETE** | Deletes a tracker; its expenses are deleted by cascade |

All queries use parameterized placeholders (`?`) to prevent SQL injection.

**Example queries** (these run against the schema as it is):

```sql
-- Budget and spending per tracker
SELECT t.name, strftime('%Y-%m', t.month_start) AS month,
       t.budget_centavos / 100.0 AS budget,
       COALESCE(SUM(e.amount_centavos), 0) / 100.0 AS spent
FROM trackers t
LEFT JOIN expenses e ON e.tracker_id = t.tracker_id
GROUP BY t.tracker_id
ORDER BY t.month_start DESC;

-- Spending by category for one tracker
SELECT c.name, SUM(e.amount_centavos) / 100.0 AS total
FROM expenses e
JOIN categories c ON c.category_id = e.category_id
WHERE e.tracker_id = 1
GROUP BY c.category_id
ORDER BY total DESC;

-- Expenses of one tracker in a date range (uses idx_expenses_tracker_date)
SELECT e.expense_date, c.name, e.description, e.amount_centavos / 100.0
FROM expenses e
JOIN categories c ON c.category_id = e.category_id
WHERE e.tracker_id = 1
  AND e.expense_date BETWEEN '2026-12-01' AND '2026-12-15'
ORDER BY e.expense_date;

-- Daily totals for one tracker
SELECT expense_date, SUM(amount_centavos) / 100.0 AS day_total
FROM expenses
WHERE tracker_id = 1
GROUP BY expense_date
ORDER BY expense_date;
```

**Single source of truth:** SQLite is the only data store.

**Transactions:** every write goes through `_write()`, which commits only if the whole operation succeeds and rolls everything back otherwise (for example, saving a tracker and its expenses is one atomic step, and an unknown category rolls back the whole save). Reads go through `_read()`, which never commits. The app reuses one shared connection.

**Efficient saving:** `ExpenseLog` remembers the expenses as they were at the last save. When the user saves, `changes()` works out which expenses are new, edited, or removed, and only those are written. Saving with no changes does not touch the database.

**Schema version and upgrade:** the database stores its layout version with `PRAGMA user_version` (currently 2). A database from the first version of the app (free-text month and category, money as `REAL`) is converted once at startup inside one transaction: months become dates, amounts become centavos, categories move into the `categories` table, and each old expense is dated the first day of its tracker's month.

**Error handling:** every `sqlite3.Error` is wrapped in a `DatabaseError`. The service passes it up and the UI shows it, so a broken database is reported as an error and never looks like an empty list.

**Layers:** `ui/` calls `services/tracker_service.py`, which calls `database/database.py`.

**Why SQLite:** it is a full relational DBMS (SQL, primary and foreign keys, `CHECK` constraints, indexes, ACID transactions), needs no server, and suits a single-user offline app. Because all SQL is in one module, moving to MySQL or SQL Server would only change `database/database.py`.

---

# Screenshots

| Screenshot | Description |
|---|---|
| ![Main Menu](screenshots/menu_dashboard.png) | **Main Dashboard:** Start Tracking, Load Trackers, and Exit buttons with the glowing title. |
| ![Create Tracker](screenshots/create_tracker.png) | **Create Tracker:** form for the tracker name, month, and budget. |
| ![Dashboard](screenshots/dashboard.png) | **Dashboard:** expense form, expense list, summary panel, and progress bar. |
| ![Over Budget](screenshots/over_budget.png) | **Over budget state:** red progress bar and the over-budget message. |
| ![Validation Error](screenshots/validation_error.png) | **Validation:** error message for an invalid expense. |
| ![Load Trackers](screenshots/load_trackers.png) | **Load Trackers:** list of saved trackers with Open, Edit, and Delete buttons. |
| ![Edit Tracker](screenshots/edit_tracker.png) | **Edit Tracker:** dialog for changing the name, month, or budget. |
| ![ERD](docs/iponomiks_erd.png) | **ERD:** the three tables and their relationships. |

---

# Testing

| # | Test | Input | Expected result | Actual result |
|---|---|---|---|---|
| 1 | Empty tracker fields | Leave name, month, or budget blank | "Please fill in all fields." message; no tracker created | "Please fill in all fields." message; no tracker created |
| 2 | Non-numeric budget | `abc` | "Budget must be a number." | "Budget must be a number." |
| 3 | Zero or negative budget | `0` or `-500` | "Budget must be greater than zero." | "Budget must be greater than zero." |
| 4 | Oversized budget | `99999999` | "Budget is too large (max 10,000,000)." | "Budget is too large (max 10,000,000)." |
| 5 | Amount with comma | `1,500` | Accepted as 1,500.00 | Accepted as 1,500.00 |
| 6 | Add expense without amount | Leave amount blank | "Please enter the amount." | "Please enter the amount." |
| 7 | Long description | More than 40 characters | "Description is too long (max 40 characters)." | "Description is too long (max 40 characters)." |
| 8 | Add valid expense | Category, description, amount | Row appears in the list; totals, bar, and category breakdown update; label shows `[UNSAVED]` | Row appears, totals and breakdown update, label shows `[UNSAVED]` |
| 9 | Safe status | Spend under 75% of the budget | Green status, "On track" message | Green status |
| 10 | Warning status | Spend 75% or more (up to 100%) of the budget | Orange status, "Careful!" message with percentage | Orange status |
| 11 | Over budget | Spend more than the budget | Red status, "Over budget by ..." message, and a pop-up the moment the budget is crossed | Red status and pop-up |
| 12 | Delete selected | Select a row, click DELETE SELECTED | Row removed and totals update | Row removed, totals updated |
| 13 | Delete with nothing selected | Click DELETE SELECTED with no selection | "Click an expense in the list first." | "Click an expense in the list first." |
| 14 | Clear all | Click CLEAR ALL, confirm | All expenses removed | All expenses removed |
| 15 | Save new tracker | Click SAVE | Label changes to `[SAVED]`; tracker appears in Load Trackers | Saved to Load Trackers and database |
| 16 | Leave without saving | Add an expense, click BACK | Prompt asks to save before leaving | Prompt asks to save |
| 17 | Reopen saved tracker | Open it from Load Trackers | Same name, month, budget, and expenses | Same name, month, budget, and expenses |
| 18 | Edit tracker | Change name, month, or budget | Changes appear in the list; expenses are kept | Expenses are kept |
| 19 | Edit budget below spending | Set budget lower than the amount spent | Confirmation says the tracker will be over budget | Confirmation that it will be over budget |
| 20 | Delete tracker | Select a tracker, click DELETE, confirm | Tracker and its expenses are removed from the list and database | Removed from the list and database |
| 21 | Open with nothing selected | Click OPEN/EDIT/DELETE with no selection | "Please select a tracker from the list first." | "Please select a tracker from the list first." |
| 22 | Missing database | Delete `iponomiks.db`, then start the app | The database and tables are recreated automatically | Created automatically |
| 23 | Window resize | Resize or change the window | Backgrounds and widgets rescale without errors | No errors when rescaling |
| 24 | Amount that rounds to zero | `0.001` as an expense amount or budget | "Amount must be greater than zero." (or "Budget ...") | Rejected |
| 25 | Invalid month | `foo` as the tracker month | "Month 'foo' is not recognised. Use a form like 'December 2026'." | Message shown; no tracker created |
| 26 | Month formats | `dec 2026`, `12/2026`, `2026-12` | All accepted and shown as `December 2026` | Accepted and shown as `December 2026` |
| 27 | Expense date by day number | Type `5` in DATE | Saved as the 5th of the tracker's month | Row shows `Dec 05` |
| 28 | Date outside the month | `2027-01-01` in a December tracker | "Date must be in December 2026." | Message shown; expense not added |
| 29 | Invalid date | `abc`, or `32` | "Date must look like YYYY-MM-DD, or just a day number." / "Day 32 does not exist in December 2026." | Both rejected with the message |
| 30 | Edit an expense | Double-click a row, change amount and date, click UPDATE EXPENSE | Row is updated in place; totals update; label shows `[UNSAVED]`; form returns to add mode | Updated in place, form back to add mode |
| 31 | Cancel edit | Start an edit, press Esc | Edit mode ends and the form is cleared | Form back to add mode |
| 32 | Edit with several rows selected | Select two rows, click EDIT SELECTED | "Click the one expense you want to edit." | Message shown |
| 33 | Save only changes | Open a saved tracker, edit one expense, delete one, add one, save | Only those three rows change in the database; other expenses keep their ids | Only the three rows changed; other ids unchanged |
| 34 | Save with no changes | Open a saved tracker and click SAVE | Nothing is written | Nothing written; label shows `[SAVED]` |
| 35 | Change tracker month | Edit a tracker from March to February with an expense on March 31 | Expense moves into February (Feb 28) | Expense dated Feb 28 |
| 36 | Upgrade an old database | Start the app with a database from the first version | Trackers and expenses are kept and shown in the new layout | Converted automatically; data kept |
| 37 | Unknown category rolls back | Save an expense with a category not in the table (tested in code) | The whole save is rejected and nothing is written | Rejected; nothing written |

---

# Known Issues / Limitations

- The month must be typed in a recognizable form (for example `December 2026`); a date picker would be easier.
- The category list exists twice: in `logic/expenses.py` (used by the dropdown) and as the starting list in `database/database.py`. The dropdown does not yet read from the database, and there is no screen to add, rename, or delete categories.
- Expenses are listed in the order they were added, not sorted by date.
- There is no search or filter for saved trackers or expenses.
- The rule that an expense date must fall inside the tracker's month is enforced in the application (`logic/validation.py`), not by a database constraint.
- Font handling and the fallback font path are Windows-specific.
- The currency is fixed to PHP.
- It is a single-user, offline app with no login, backup, or export (CSV/PDF).
- No automated unit tests yet; testing was done manually.
- `.gitignore` excludes `*.db`, so `database/iponomiks.db` is not version-controlled; the database is recreated on first run.
- The database is SQLite, not a client-server DBMS such as MySQL or SQL Server.

**Possible future work:** CSV/PDF export, per-category budgets, recurring expenses, a date picker for the month and expenses, a search box on the load screen, building the category list from the database, sorting expenses by date, and unit tests for the `logic/` modules.

---

# Author

- **Name:** *Red Liegh B. Gonzales*
- **Section:** *CS26L(3581)*
 
 