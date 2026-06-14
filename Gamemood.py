"""
GameMood Data Pipeline
======================
Extrae datos de la Steam Web API, los transforma con pandas
y los carga en una base de datos SQLite para análisis.

Autor: Arturo Urra Galdames
"""

import os
import sqlite3
import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# ─── CONFIGURACIÓN ────────────────────────────────────────────────────────────

STEAM_API_KEY = os.getenv("STEAM_API_KEY", "TU_API_KEY_AQUI")
STEAM_ID      = os.getenv("STEAM_ID",      "TU_STEAM_ID_AQUI")
DB_PATH       = "outputs/gamemood.db"

# ─── EXTRACCIÓN (Extract) ─────────────────────────────────────────────────────

def extract_owned_games(api_key: str, steam_id: str) -> list[dict]:
    """Obtiene la biblioteca de juegos del usuario desde la Steam API."""
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
    params = {
        "key": api_key,
        "steamid": steam_id,
        "include_appinfo": True,
        "include_played_free_games": True,
        "format": "json",
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    games = response.json().get("response", {}).get("games", [])
    print(f"[EXTRACT] {len(games)} juegos obtenidos desde Steam API")
    return games


def extract_player_summary(api_key: str, steam_id: str) -> dict:
    """Obtiene el resumen del perfil del jugador."""
    url = "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/"
    params = {"key": api_key, "steamids": steam_id}
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    players = response.json().get("response", {}).get("players", [])
    return players[0] if players else {}


# ─── TRANSFORMACIÓN (Transform) ───────────────────────────────────────────────

def transform_games(raw_games: list[dict]) -> pd.DataFrame:
    """
    Limpia y enriquece los datos de juegos:
    - Convierte minutos a horas
    - Clasifica por nivel de uso
    - Extrae campos relevantes
    """
    df = pd.DataFrame(raw_games)

    # Renombrar columnas para claridad
    df = df.rename(columns={
        "appid":             "app_id",
        "name":              "nombre",
        "playtime_forever":  "minutos_jugados_total",
        "playtime_2weeks":   "minutos_jugados_2semanas",
        "img_icon_url":      "icono_url",
    })

    # Asegurar columna de 2 semanas aunque esté ausente
    if "minutos_jugados_2semanas" not in df.columns:
        df["minutos_jugados_2semanas"] = 0
    df["minutos_jugados_2semanas"] = df["minutos_jugados_2semanas"].fillna(0)

    # Convertir minutos a horas (redondeado a 1 decimal)
    df["horas_total"]    = (df["minutos_jugados_total"]    / 60).round(1)
    df["horas_2semanas"] = (df["minutos_jugados_2semanas"] / 60).round(1)

    # Clasificar nivel de uso
    def clasificar_uso(horas: float) -> str:
        if horas == 0:
            return "Sin jugar"
        elif horas < 5:
            return "Probado"
        elif horas < 20:
            return "Casual"
        elif horas < 100:
            return "Regular"
        else:
            return "Veterano"

    df["categoria_uso"] = df["horas_total"].apply(clasificar_uso)

    # Columna de timestamp de extracción
    df["extraido_en"] = datetime.utcnow().isoformat()

    # Seleccionar y ordenar columnas finales
    cols = [
        "app_id", "nombre", "minutos_jugados_total", "horas_total",
        "minutos_jugados_2semanas", "horas_2semanas",
        "categoria_uso", "extraido_en",
    ]
    df = df[[c for c in cols if c in df.columns]]
    df = df.sort_values("horas_total", ascending=False).reset_index(drop=True)

    print(f"[TRANSFORM] {len(df)} juegos transformados")
    print(df["categoria_uso"].value_counts().to_string())
    return df


# ─── CARGA (Load) ─────────────────────────────────────────────────────────────

def load_to_sqlite(df: pd.DataFrame, db_path: str) -> None:
    """Carga el DataFrame en una base de datos SQLite."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        df.to_sql("juegos", conn, if_exists="replace", index=False)
        # Vista analítica: top 10 por horas jugadas
        conn.execute("""
            CREATE VIEW IF NOT EXISTS top_10_juegos AS
            SELECT nombre, horas_total, categoria_uso
            FROM juegos
            ORDER BY horas_total DESC
            LIMIT 10
        """)
    print(f"[LOAD] Datos cargados en {db_path}")


# ─── ANÁLISIS Y VISUALIZACIONES ───────────────────────────────────────────────

def generate_report(db_path: str) -> None:
    """Genera visualizaciones y un reporte de texto desde la base de datos."""
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql("SELECT * FROM juegos", conn)

    os.makedirs("outputs", exist_ok=True)

    # ── Figura 1: Distribución por categoría de uso ──
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("GameMood — Análisis de Biblioteca Steam", fontsize=14, fontweight="bold")

    categoria_counts = df["categoria_uso"].value_counts()
    colors = ["#1b2838", "#2a475e", "#c7d5e0", "#66c0f4", "#4c6b8a"]
    axes[0].pie(
        categoria_counts.values,
        labels=categoria_counts.index,
        autopct="%1.1f%%",
        colors=colors[:len(categoria_counts)],
        startangle=140,
    )
    axes[0].set_title("Distribución por categoría de uso")

    # ── Figura 2: Top 10 juegos más jugados ──
    top10 = df.nlargest(10, "horas_total")
    sns.barplot(
        data=top10,
        x="horas_total",
        y="nombre",
        palette="Blues_d",
        ax=axes[1],
    )
    axes[1].set_title("Top 10 juegos por horas jugadas")
    axes[1].set_xlabel("Horas totales")
    axes[1].set_ylabel("")

    plt.tight_layout()
    plt.savefig("outputs/reporte_gamemood.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("[REPORT] Gráfico guardado en outputs/reporte_gamemood.png")

    # ── Reporte de texto ──
    total_juegos   = len(df)
    total_horas    = df["horas_total"].sum()
    jugados        = df[df["horas_total"] > 0]
    pct_jugados    = (len(jugados) / total_juegos * 100).round(1)
    top1           = df.iloc[0]

    reporte = f"""
=== GAMEMOOD — REPORTE DE BIBLIOTECA ===
Generado: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

Total de juegos en biblioteca : {total_juegos}
Juegos alguna vez jugados     : {len(jugados)} ({pct_jugados}%)
Total de horas jugadas        : {total_horas:.1f} h
Juego más jugado              : {top1['nombre']} ({top1['horas_total']} h)

Distribución por categoría:
{df['categoria_uso'].value_counts().to_string()}
"""
    with open("outputs/reporte_gamemood.txt", "w", encoding="utf-8") as f:
        f.write(reporte)
    print(reporte)


# ─── PIPELINE PRINCIPAL ───────────────────────────────────────────────────────

def run_pipeline():
    print("=" * 50)
    print("  GAMEMOOD DATA PIPELINE")
    print("=" * 50)

    # E → T → L → Report
    raw_games = extract_owned_games(STEAM_API_KEY, STEAM_ID)
    df_clean  = transform_games(raw_games)
    load_to_sqlite(df_clean, DB_PATH)
    generate_report(DB_PATH)

    print("\n✅ Pipeline completado exitosamente.")


if __name__ == "__main__":
    run_pipeline()
