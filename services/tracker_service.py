import re
from dataclasses import dataclass, field
from datetime import date

import database
from database import DatabaseError  
from logic.budget import Budget, BudgetStatus
from logic.validation import ValidationError, parse_year

__all__ = [
    "DatabaseError", "DashboardOverview", "init", "list_trackers",
    "get_overview", "load_tracker", "save_tracker", "update_details",
    "delete_tracker", "month_start",
]


@dataclass
class DashboardOverview:
    trackers: list = field(default_factory=list)
    budget: float = 0.0
    spent: float = 0.0
    entries: int = 0
    over_count: int = 0
    categories: list = field(default_factory=list)  
    status: str = None     
    fraction: float = 0.0
    percent: float = 0.0
    message: str = ""


def init():
    database.init_db()


def list_trackers():
    """Rows of (id, name, month, budget, created, spent, count), newest first."""
    return database.get_tracker_overview()


def get_overview():
    rows = list(database.get_tracker_overview())

    total_budget = sum(row[3] for row in rows)
    total_spent = round(sum(row[5] for row in rows), 2)
    over_count = sum(1 for row in rows
                     if Budget(row[3]).status(row[5]) == BudgetStatus.OVER)

    overview = DashboardOverview(
        trackers=rows,
        budget=total_budget,
        spent=total_spent,
        entries=sum(row[6] for row in rows),
        over_count=over_count,
        categories=list(database.get_category_totals()),
    )
    if total_budget > 0:
        plan = Budget(total_budget)
        overview.status = plan.status(total_spent)
        overview.fraction = plan.bar_fraction(total_spent)
        overview.percent = plan.percent_used(total_spent)
        overview.message = plan.message(total_spent)
    return overview


def load_tracker(tracker_id):
    """Return (tracker_row, expenses), or None if the tracker no longer exists."""
    tracker = database.get_tracker(tracker_id)
    if tracker is None:
        return None
    return tracker, database.get_tracker_expenses(tracker_id)


def month_start(month, year=None, prefilled_year=None):
    """First day of the chosen month, e.g. ('December', '2027') -> 2027-12-01.

    `year` is the text of the year box. A year typed inside `month`
    ('Dec 2027') is used only if the year box was left as `prefilled_year`;
    otherwise the two must match.
    """
    year_value = None if year is None else parse_year(year)
    try:
        start = date.fromisoformat(database.month_to_start(month, year_value))
    except DatabaseError as error:
        raise ValidationError(str(error), "month") from None

    typed_year = re.search(r"\d{4}", month)
    if (year_value is not None and typed_year and start.year != year_value
            and year_value != prefilled_year):
        raise ValidationError(
            f"The month says {start.year} but the year box says {year_value}. "
            "Please make them match.", "year")
    return start


def _new_row(item):
    return (item.category, item.description, item.amount,
            item.expense_date.isoformat())


def save_tracker(tracker_id, name, month, budget, log):
    """Save a tracker. Only expenses that changed are written, in one
    transaction. Returns the tracker id."""
    inserts, updates, deletes = log.changes()
    new_rows = [_new_row(item) for item in inserts]

    if tracker_id is None:
        tracker_id, new_ids = database.save_tracker(name, month, budget, new_rows)
    elif inserts or updates or deletes:
        new_ids = database.apply_expense_changes(
            tracker_id, new_rows,
            [(item.expense_id, *_new_row(item)) for item in updates], deletes)
    else:
        return tracker_id

    log.commit(new_ids)
    return tracker_id


def update_details(tracker_id, name, month, budget):
    database.update_tracker_details(tracker_id, name, month, budget)


def delete_tracker(tracker_id):
    database.delete_tracker(tracker_id)