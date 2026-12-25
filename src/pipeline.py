import pandas as pd

from src.generator import generate_readings
from src.buffer import ReadingBuffer
from src.sliding_window import moving_average
from src.alerts import detect_alerts
from src.postgres_storage import (
    save_readings_postgres,
    save_alerts_postgres
)
from src.textdashboard import render_dashboard


def run_pipeline(n=20, sensor_id="s1", window_size=5, seed=42):

    # 1. Générer les mesures
    values = generate_readings(n, seed=seed)

    # 2. Créer les timestamps
    timestamps = pd.date_range(
        end=pd.Timestamp.now().floor("s"),
        periods=n,
        freq="s"
    )

    # 3. Ajouter les mesures dans le buffer
    buffer = ReadingBuffer(maxlen=max(n, 1))

    for timestamp, value in zip(timestamps, values):
        buffer.add(timestamp, sensor_id, value)

    df = buffer.to_dataframe()

    # 4. Calculer la moyenne glissante
    averages = moving_average(
        df["value"].tolist(),
        window_size
    )

    # 5. Détecter les alertes sur les moyennes glissantes
    alert_data = df[["timestamp", "sensor_id"]].copy()
    alert_data["value"] = averages

    alerts = detect_alerts(alert_data)

    # 6. Enregistrer les mesures dans PostgreSQL
    saved = save_readings_postgres(df)
    saved_alerts = save_alerts_postgres(alerts)

    # 7. Afficher le dashboard
    print(render_dashboard(df, alerts))
    print(f"Mesures enregistrées : {saved}")
    print(f"Alertes enregistrées : {saved_alerts}")

    return df, alerts


if __name__ == "__main__":
    run_pipeline()