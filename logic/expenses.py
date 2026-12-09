from dataclasses import dataclass, field, replace
from datetime import date
from typing import Optional

from logic.validation import (
    parse_expense_date, parse_money, validate_category, validate_description,
)

CATEGORIES = [
    "Food",
    "Transportation",
    "School Supplies",
    "Tuition & Fees",
    "Boarding / Rent",
    "Load & Internet",
    "Utilities",
    "Health",
    "Entertainment",
    "Shopping",
    "Savings",
    "Others",
]


@dataclass(frozen=True)
class ExpenseItem:
    category: str
    description: str
    amount: float
    expense_date: date = field(default_factory=date.today)
    expense_id: Optional[int] = None  # None until the expense is saved


class ExpenseLog:
    """The expenses of one tracker, remembering what changed since the last save.

    `period` is the first day of the tracker's month. `items` are database
    rows of (expense_id, category, description, amount, 'YYYY-MM-DD').
    """

    def __init__(self, items=None, period=None):
        self.period = period
        self._items = [
            ExpenseItem(category, description or "", float(amount),
                        date.fromisoformat(expense_date), expense_id)
            for expense_id, category, description, amount, expense_date
            in (items or [])
        ]
        self._baseline = {item.expense_id: item for item in self._items}

    def _validated(self, category, description, amount_text, date_text):
        return dict(
            category=validate_category(category, CATEGORIES),
            description=validate_description(description),
            amount=parse_money(amount_text, "amount"),
            expense_date=parse_expense_date(date_text, self.period),
        )

    def add(self, category, description, amount_text, date_text=""):
        item = ExpenseItem(**self._validated(category, description,
                                             amount_text, date_text))
        self._items.append(item)
        return item

    def update(self, index, category, description, amount_text, date_text=""):
        """Replace the expense at `index`, keeping its database id."""
        fields = self._validated(category, description, amount_text, date_text)
        self._items[index] = replace(self._items[index], **fields)
        return self._items[index]

    def remove(self, indexes):
        for index in sorted(set(indexes), reverse=True):
            if 0 <= index < len(self._items):
                del self._items[index]

    def clear(self):
        self._items.clear()

    def total(self):
        return round(sum(item.amount for item in self._items), 2)

    def changes(self):
        """(items to insert, items to update, ids to delete) since the last save."""
        inserts = [i for i in self._items if i.expense_id is None]
        updates = [i for i in self._items
                   if i.expense_id is not None and i != self._baseline.get(i.expense_id)]
        present = {i.expense_id for i in self._items}
        deletes = [eid for eid in self._baseline if eid not in present]
        return inserts, updates, deletes

    def commit(self, new_ids):
        """Call after a successful save with the ids given to the inserted items."""
        ids = iter(new_ids)
        self._items = [replace(i, expense_id=next(ids)) if i.expense_id is None else i
                       for i in self._items]
        self._baseline = {i.expense_id: i for i in self._items}

    @property
    def items(self):
        return list(self._items)

    def __len__(self):
        return len(self._items)
