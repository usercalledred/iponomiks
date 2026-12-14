import math
from datetime import date

MAX_DESCRIPTION_LENGTH = 40
MAX_AMOUNT = 10_000_000
MIN_YEAR, MAX_YEAR = 2000, 2100


class ValidationError(ValueError):

    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


def parse_money(text, field="amount"):
  
    cleaned = str(text).strip().replace(",", "").replace(" ", "")
    label = field.capitalize()

    if not cleaned:
        raise ValidationError(f"Please enter the {field}.", field)

    try:
        value = float(cleaned)
    except ValueError:
        raise ValidationError(f"{label} must be a number.", field) from None

    if math.isnan(value) or math.isinf(value):
        raise ValidationError(f"{label} must be a real number.", field)

    # Round first, then check: 0.001 rounds to 0.00 and must be rejected.
    value = round(value, 2)

    if not value > 0:
        raise ValidationError(f"{label} must be greater than zero.", field)
    if value > MAX_AMOUNT:
        raise ValidationError(f"{label} is too large (max {MAX_AMOUNT:,}).", field)

    return value


def parse_year(text):
    cleaned = str(text).strip()
    if not cleaned:
        raise ValidationError("Please enter the year.", "year")
    if not cleaned.isdecimal() or not MIN_YEAR <= int(cleaned) <= MAX_YEAR:
        raise ValidationError(
            f"Year must be a number from {MIN_YEAR} to {MAX_YEAR}.", "year")
    return int(cleaned)


def validate_category(category, allowed):
    category = str(category).strip()
    if category not in allowed:
        raise ValidationError("Please choose a category from the list.", "category")
    return category


def validate_description(text):
    text = " ".join(str(text).split())
    if len(text) > MAX_DESCRIPTION_LENGTH:
        raise ValidationError(
            f"Description is too long (max {MAX_DESCRIPTION_LENGTH} characters).",
            "description",
        )
    return text


def default_expense_date(period=None):
    """Today if it falls in the tracker's month, otherwise the 1st of that month."""
    today = date.today()
    if period is None or (today.year, today.month) == (period.year, period.month):
        return today
    return period


def parse_expense_date(text, period=None):
    """Accept 'YYYY-MM-DD' or just a day number (meaning that day of the month).

    `period` is the first day of the tracker's month; when given, the date
    must fall inside that month. An empty text gives the default date.
    """
    cleaned = str(text).strip()
    if not cleaned:
        return default_expense_date(period)

    if cleaned.isdecimal():
        if period is None:
            raise ValidationError("Enter the full date as YYYY-MM-DD.", "date")
        try:
            return period.replace(day=int(cleaned))
        except ValueError:
            raise ValidationError(
                f"Day {cleaned} does not exist in {period:%B %Y}.", "date") from None

    try:
        value = date.fromisoformat(cleaned)
    except ValueError:
        raise ValidationError(
            "Date must look like YYYY-MM-DD, or just a day number.", "date") from None

    if period is not None and (value.year, value.month) != (period.year, period.month):
        raise ValidationError(f"Date must be in {period:%B %Y}.", "date")
    return value
