import pandas as pd
from datetime import datetime
from db import db, Transaction, Anomaly

def run_anomaly_detection(user_id=None):
    """
    Load transactions from DB, run anomaly rules, and save anomalies.
    Prevents duplicates.
    """
    query = Transaction.query
    if user_id:
        query = query.filter_by(user_id=user_id)

    tx_list = query.all()
    if not tx_list:
        return 0

    # Convert DB rows to DataFrame
    data = [{
        "id": t.id,
        "tx_date": t.tx_date,
        "description": t.description or "",
        "category": t.category or "",
        "merchant": t.merchant or "",
        "amount": t.amount
    } for t in tx_list]

    df = pd.DataFrame(data)
    df["merchant"] = df["merchant"].fillna("")
    df["category"] = df["category"].fillna("")

    anomalies_count = 0

    # ============= RULE 1: HIGH AMOUNT =============
    mean_amt = df["amount"].mean()
    std_amt = df["amount"].std()

    if std_amt and std_amt > 0:
        threshold = mean_amt + 2 * std_amt
        high_amt_df = df[df["amount"] > threshold]

        for _, row in high_amt_df.iterrows():
            if not _anomaly_exists(row["id"], "HIGH_AMOUNT"):
                _create_anomaly(
                    row["id"],
                    anomaly_type="HIGH_AMOUNT",
                    severity="HIGH",
                    score=float((row["amount"] - mean_amt) / std_amt),
                    details=f"Amount {row['amount']} greater than threshold {threshold:.2f}"
                )
                anomalies_count += 1

    # ============= RULE 2: NEW MERCHANT =============
    merchant_counts = df["merchant"].value_counts()
    new_merchants = merchant_counts[merchant_counts == 1].index
    new_m_df = df[df["merchant"].isin(new_merchants)]

    for _, row in new_m_df.iterrows():
        if not _anomaly_exists(row["id"], "NEW_MERCHANT"):
            _create_anomaly(
                row["id"],
                anomaly_type="NEW_MERCHANT",
                severity="MEDIUM",
                score=1.0,
                details=f"First time transaction with merchant '{row['merchant']}'"
            )
            anomalies_count += 1

    # ============= RULE 3: RARE CATEGORY =============
    category_counts = df["category"].value_counts(normalize=True)
    rare_categories = category_counts[category_counts < 0.02].index
    rare_cat_df = df[df["category"].isin(rare_categories)]

    for _, row in rare_cat_df.iterrows():
        if not _anomaly_exists(row["id"], "RARE_CATEGORY"):
            _create_anomaly(
                row["id"],
                anomaly_type="RARE_CATEGORY",
                severity="LOW",
                score=0.5,
                details=f"Category '{row['category']}' is rarely used"
            )
            anomalies_count += 1

    db.session.commit()
    return anomalies_count


# Helper to prevent duplicate anomalies
def _anomaly_exists(transaction_id, anomaly_type):
    return Anomaly.query.filter_by(
        transaction_id=transaction_id,
        anomaly_type=anomaly_type
    ).first() is not None


def _create_anomaly(transaction_id, anomaly_type, severity, score, details):
    anomaly = Anomaly(
        transaction_id=transaction_id,
        anomaly_type=anomaly_type,
        severity=severity,
        score=score,
        details=details,
        created_at=datetime.now()
    )
    db.session.add(anomaly)
