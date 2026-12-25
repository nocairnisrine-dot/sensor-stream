import pandas as pd
from src.db import engine

COLUMNS = ["timestamp", "sensor_id", "value"]
TABLE = "readings"


def save_readings_postgres(df):
    """Enregistre les mesures dans PostgreSQL."""

    missing = [c for c in COLUMNS if c not in df.columns]

    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")

    data = df[COLUMNS].copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"])

    if data.empty:
        return 0

    db_engine = engine()

    with db_engine.begin() as conn:
        data.to_sql(
            TABLE,
            conn,
            if_exists="append",
            index=False
        )

    return len(data)
ALERT_COLUMNS = ["timestamp", "sensor_id", "value", "reason"]


def save_alerts_postgres(df):
    """Enregistre les alertes dans PostgreSQL."""

    missing = [c for c in ALERT_COLUMNS if c not in df.columns]

    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")

    data = df[ALERT_COLUMNS].copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"])

    db_engine = engine()

    with db_engine.begin() as conn:
        conn.exec_driver_sql("""
            CREATE TABLE IF NOT EXISTS alerts (
                timestamp TIMESTAMP NOT NULL,
                sensor_id VARCHAR(100) NOT NULL,
                value DOUBLE PRECISION NOT NULL,
                reason VARCHAR(50) NOT NULL
            )
        """)

        if not data.empty:
            data.to_sql(
                "alerts",
                conn,
                if_exists="append",
                index=False
            )

    return len(data)