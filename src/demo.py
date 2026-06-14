"""
GameMood Pipeline — Demo con datos simulados
============================================
Corre el pipeline completo sin necesitar API key de Steam.
Ideal para demostrar el proyecto en entrevistas o en GitHub.
"""

import sqlite3
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

DEMO_GAMES = [
    {"app_id": 570,    "nombre": "Dota 2",                    "minutos_jugados_total": 12450},
    {"app_id": 730,    "nombre": "CS2",                       "minutos_jugados_total": 8200},
    {"app_id": 292030, "nombre": "The Witcher 3",             "minutos_jugados_total": 3100},
    {"app_id": 1091500,"nombre": "Cyberpunk 2077",            "minutos_jugados_total": 2800},
    {"app_id": 391220, "nombre": "Rise of the Tomb Raider",   "minutos_jugados_total": 900},
    {"app_id": 1172470,"nombre": "Apex Legends",              "minutos_jugados_total": 750},
    {"app_id": 644930, "nombre": "They Are Billions",         "minutos_jugados_total": 540},
    {"app_id": 413150, "nombre": "Stardew Valley",            "minutos_jugados_total": 380},
    {"app_id": 367520, "nombre": "Hollow Knight",             "minutos_jugados_total": 220},
    {"app_id": 1145360,"nombre": "Hades",                     "minutos_jugados_total": 180},
    {"app_id": 990080, "nombre": "Hogwarts Legacy",           "minutos_jugados_total": 60},
    {"app_id": 105600, "nombre": "Terraria",                  "minutos_jugados_total": 30},
    {"app_id": 374320, "nombre": "Dark Souls III",            "minutos_jugados_total": 0},
    {"app_id": 400,    "nombre": "Portal",                    "minutos_jugados_total": 0},
    {"app_id": 620,    "nombre": "Portal 2",                  "minutos_jugados_total": 0},
]

DB_PATH = "outputs/gamemood_demo.db"

def transform(raw: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(raw)
    df["horas_total"] = (df["minutos_jugados_total"] / 60).round(1)

    def cat(h):
        if h == 0:   return "Sin jugar"
        if h < 5:    return "Probado"
        if h < 20:   return "Casual"
        if h < 100:  return "Regular"
        return "Veterano"

    df["categoria_uso"] = df["horas_total"].apply(cat)
    df["extraido_en"]   = datetime.utcnow().isoformat()
    return df.sort_values("horas_total", ascending=False).reset_index(drop=True)

def load(df: pd.DataFrame) -> None:
    os.makedirs("outputs", exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("juegos", conn, if_exists="replace", index=False)
    print(f"[LOAD] {len(df)} registros cargados en {DB_PATH}")

def report(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("GameMood — Demo Biblioteca Steam", fontsize=14, fontweight="bold")

    counts = df["categoria_uso"].value_counts()
    colors = ["#1b2838", "#2a475e", "#c7d5e0", "#66c0f4", "#4c6b8a"]
    axes[0].pie(counts.values, labels=counts.index, autopct="%1.1f%%",
                colors=colors[:len(counts)], startangle=140)
    axes[0].set_title("Distribución por categoría")

    top10 = df.nlargest(10, "horas_total")
    sns.barplot(data=top10, x="horas_total", y="nombre", palette="Blues_d", ax=axes[1])
    axes[1].set_title("Top 10 por horas jugadas")
    axes[1].set_xlabel("Horas totales")
    axes[1].set_ylabel("")

    plt.tight_layout()
    plt.savefig("outputs/reporte_gamemood_demo.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("[REPORT] Guardado en outputs/reporte_gamemood_demo.png")

    print(f"\nTotal juegos    : {len(df)}")
    print(f"Total horas     : {df['horas_total'].sum():.1f} h")
    print(f"Juego top       : {df.iloc[0]['nombre']} ({df.iloc[0]['horas_total']} h)")
    print(f"\nCategorías:\n{df['categoria_uso'].value_counts().to_string()}")

if __name__ == "__main__":
    print("=== GAMEMOOD DEMO PIPELINE ===")
    df = transform(DEMO_GAMES)
    load(df)
    report(df)
    print("\n✅ Demo completado.")
