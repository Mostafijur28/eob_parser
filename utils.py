from datetime import datetime


def parse_money(value):

    if value is None:
        return None

    value = value.strip()

    negative = (
        value.startswith("(")
        and value.endswith(")")
    )

    value = (
        value.replace("$", "")
        .replace(",", "")
        .replace("(", "")
        .replace(")", "")
    )

    amount = float(value)

    if negative:
        amount *= -1

    return amount


def normalize_date(value):

    formats = [
        "%m/%d/%y",
        "%m/%d/%Y",
        "%Y%m%d"
    ]

    for fmt in formats:

        try:
            return datetime.strptime(
                value,
                fmt
            ).strftime("%Y-%m-%d")

        except Exception:
            pass

    return value