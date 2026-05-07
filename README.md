# 🛡️ Mini SIEM en Tiempo Real  
### Kafka + Spark Streaming + Machine Learning + Streamlit + Docker

Este proyecto implementa un **Mini SIEM (Security Information and Event Management)** capaz de:

- Ingerir eventos de red en tiempo real mediante **Kafka**
- Procesarlos con **Spark Structured Streaming**
- Aplicar un **modelo de Machine Learning** entrenado previamente
- Detectar eventos sospechosos o maliciosos
- Visualizar todo en un **dashboard en tiempo real con Streamlit**
- Ejecutarse completamente en **contenedores Docker**

Es un proyecto final para la asignatura *Computación sobre Datos Masivos*.

---

# 📌 **Arquitectura General**
┌────────────┐      ┌──────────────┐      ┌────────────────────┐      ┌──────────────────┐
│ Generator   │ ---> │   Kafka       │ ---> │ Spark Streaming     │ ---> │ Streamlit Dashboard│
└────────────┘      └──────────────┘      └────────────────────┘      └──────────────────┘


### Componentes:
- **Generator** → Produce logs simulados en JSON y los envía a Kafka  
- **Kafka** → Topic `logs` con eventos en tiempo real  
- **Spark Streaming** → Consume Kafka, aplica pipeline + modelo ML, genera predicciones  
- **Streamlit** → Dashboard en vivo leyendo archivos JSON generados por Spark  
- **Docker Compose** → Orquesta todo el sistema  

---

# 📁 **Estructura del Proyecto**

Mini-SIEM/
│
├── docker-compose.yml
├── requirements.txt
├── run_siem.sh
├── README.md
│
├── modelos/
│   ├── pipeline_model/
│   └── rf_model/
│
├── data_siem/
│   ├── parquet_siem/
│   └── blacklist.csv
│
├── data/
│   └── proyecto/
│       ├── generator.py
│       ├── streaming_job.py
│       ├── streamlit_app.py
│       └── output/   (vacío)


---

# ⚙️ **Requisitos**

- Docker Desktop instalado  
- Git Bash (para ejecutar scripts `.sh` en Windows)  
- Python solo si deseas abrir el notebook (no necesario para ejecutar el SIEM)

---

# 🚀 **Cómo levantar el Mini SIEM**

## 1️⃣ Clonar el repositorio

## 2️⃣ Levantar los contenedores

docker compose up -d

Esto inicia:

- Kafka  
- Zookeeper  
- Spark Master  
- Spark Worker  
- Jupyter Notebook  

## 3️⃣ Ejecutar el SIEM completo

En **Git Bash** (NO PowerShell):

- Ejecutar el GENERADOR (generator.py)

docker exec -it -u 0 jupyter bash

pip install kafka-python

cd /opt/spark/data/proyecto
python generator.py
 
- Ejecutar SPARK STREAMING (streaming_job.py)

docker exec -it -u 0 spark-master bash

/opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /opt/spark/data/proyecto/streaming_job.py
 
- Ejecutar el Dashboard (Streamlit)

docker exec -it -u 0 jupyter bash

pip install streamlit streamlit-autorefresh pandas altair pydeck

cd /opt/spark/data/proyecto
streamlit run streamlit_app.py --server.port=8501 --server.address=0.0.0.0

## 4️⃣ Abrir el dashboard

👉 http://localhost:8501

---

# 🛑 **Cómo detener el sistema**

La forma correcta:

docker compose down


Esto detiene:

- Generator  
- Spark Streaming  
- Streamlit  
- Kafka  
- Spark  
- Todo el cluster  

---

# 📊 **Dashboard en Tiempo Real**

El dashboard muestra:

- Logs recientes  
- Alertas detectadas  
- Gráficas:
  - Eventos por tipo  
  - Severidad  
  - IPs origen  
  - País  
  - Actividad por hora  
  - Heatmap hora vs severidad  

---

# 🤖 **Machine Learning**

El modelo utilizado es un **Random Forest** entrenado previamente con:

- Features numéricas  
- Features categóricas  
- Pipeline de Spark ML  
- Dataset de eventos de red simulados  

El pipeline y el modelo se cargan en:

/modelos/pipeline_model
/modelos/rf_model


---

# 🔥 **Spark Streaming**

El job de streaming:

- Lee desde Kafka  
- Aplica feature engineering  
- Aplica el pipeline ML  
- Genera predicciones  
- Escribe resultados en JSON en:

/opt/spark/data/proyecto/output/logs_clean


---

# 📘 **Jupyter Notebook**

El notebook **NO ejecuta Spark Streaming**.  
Solo documenta:

- El proceso de entrenamiento  
- Análisis del dataset  
- Explicación del pipeline  
- Explicación del modelo  
- Ejemplos de logs  
- Diagramas del sistema  

La celda final explica que el streaming se ejecuta fuera del notebook mediante `run_siem.sh`.

---

# 📦 **requirements.txt**

Incluye las dependencias del dashboard:

streamlit
streamlit-autorefresh
pandas
altair
pydeck
kafka-python


---

# 🧪 **Cómo probar que funciona**

1. Abre el dashboard  
2. Verás logs llegando en tiempo real  
3. Spark clasificará eventos como:
   - benignos  
   - sospechosos  
   - ataques  
4. Las gráficas se actualizan automáticamente  

---

# 🎓 **Sección para el Profesor**

Este proyecto cumple con todos los requisitos de la asignatura:

### ✔ Ingesta en tiempo real  
Kafka + generator

### ✔ Procesamiento distribuido  
Spark Structured Streaming

### ✔ Machine Learning aplicado en streaming  
Random Forest + Pipeline ML

### ✔ Visualización en tiempo real  
Streamlit

### ✔ Contenedores  
Docker Compose

### ✔ Documentación  
Notebook + README

### ✔ Reproducibilidad  
Script `run_siem.sh` + docker-compose

---


