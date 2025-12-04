import pandas as pd
from datetime import datetime
from db import db, Transaction

DATE_FORMATS = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"]

def parse_date(value):
    """Try multiple date formats until one works."""
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unknown date format: {value}")

def save_transactions_from_csv(file_storage, user_id=None):
    df = pd.read_csv(file_storage)

    # Columns that must always be present
    base_required = {"description", "category", "merchant", "account", "amount"}

    if not base_required.issubset(df.columns):
        raise ValueError(f"CSV must contain columns: {base_required}")

    # At least one date column must exist
    if "date" not in df.columns and "tx_date" not in df.columns:
        raise ValueError("CSV must contain 'date' or 'tx_date' column")

    for _, row in df.iterrows():
        # read whichever exists
        date_value = (
            str(row["date"]) if "date" in df.columns else str(row["tx_date"])
        )
        tx_date = parse_date(date_value)

        tx = Transaction(
            user_id=user_id,
            tx_date=tx_date,
            description=str(row["description"]),
            category=str(row["category"]),
            merchant=str(row["merchant"]),
            account=str(row["account"]),
            amount=float(row["amount"]),
            created_at=datetime.now()
        )

        db.session.add(tx)

    db.session.commit()
