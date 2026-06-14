# 🎮 GameMood Data Pipeline

> **ETL pipeline** que extrae datos de la Steam Web API, los transforma con pandas y los carga en SQLite para análisis exploratorio de hábitos de juego.

---

## 📌 Descripción / Description

**ES:** Pipeline de datos end-to-end que consume la API pública de Steam, limpia y enriquece los datos con pandas, los persiste en SQLite y genera visualizaciones automáticas con matplotlib/seaborn.

**EN:** End-to-end data pipeline that consumes Steam's public API, cleans and enriches game data using pandas, persists it in SQLite, and automatically generates visualizations with matplotlib/seaborn.

---

## 🏗️ Arquitectura del pipeline

```
Steam Web API
     │
     ▼
[EXTRACT]  src/pipeline.py → raw JSON de biblioteca del usuario
     │
     ▼
[TRANSFORM] pandas → limpieza, conversión min→horas, clasificación por uso
     │
     ▼
[LOAD]      SQLite → tabla `juegos` + vista `top_10_juegos`
     │
     ▼
[REPORT]    matplotlib/seaborn → PNG + resumen en texto
```

---

## 🛠️ Stack técnico / Tech stack

| Capa | Tecnología |
|------|-----------|
| Extracción | `requests` + Steam Web API |
| Transformación | `pandas` |
| Almacenamiento | `SQLite` |
| Visualización | `matplotlib`, `seaborn` |
| Lenguaje | Python 3.10+ |

---

## ⚙️ Instalación y uso

```bash
# 1. Clonar el repositorio
git clone https://github.com/arturourg/gamemood-data-pipeline.git
cd gamemood-data-pipeline

# 2. Instalar dependencias
pip install -r requirements.txt

# 3a. Ejecutar con datos reales (requiere API key de Steam)
export STEAM_API_KEY="tu_api_key"
export STEAM_ID="tu_steam_id_64"
python src/pipeline.py

# 3b. Ejecutar demo sin API key (datos simulados)
python src/demo.py
```

**Obtener API Key de Steam:** https://steamcommunity.com/dev/apikey  
**Obtener Steam ID64:** https://steamid.io/

---

## 📊 Resultados / Results

El pipeline genera en `outputs/`:

- `gamemood_demo.db` — base de datos SQLite con tabla `juegos`
- `reporte_gamemood_demo.png` — visualizaciones (distribución por categoría + top 10)
- `reporte_gamemood.txt` — resumen estadístico en texto

**Ejemplo de salida:**

| Categoría | Descripción |
|-----------|-------------|
| Veterano | +100 horas jugadas |
| Regular | 20–100 horas |
| Casual | 5–20 horas |
| Probado | 1–5 horas |
| Sin jugar | 0 horas |

---

## 📁 Estructura del proyecto

```
gamemood-data-pipeline/
├── src/
│   ├── pipeline.py     # Pipeline con API real
│   └── demo.py         # Demo con datos simulados
├── outputs/            # Generado al ejecutar
├── requirements.txt
└── README.md
```

---

## 👤 Autor

**Arturo Urra Galdames** — [GitHub](https://github.com/arturourg) · [LinkedIn](https://linkedin.com/in/arturourragaldames)
