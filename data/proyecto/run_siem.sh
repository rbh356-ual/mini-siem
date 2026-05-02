#!/bin/bash

echo "=== 🚀 Iniciando Mini-SIEM desde cero ==="

echo "1) Instalando Streamlit si no está instalado..."
pip install streamlit streamlit-autorefresh pandas altair pydeck >/dev/null 2>&1

echo "2) Iniciando generator..."
docker exec -d spark-master bash -c "python3 /opt/spark/data/proyecto/generator.py"

echo "3) Iniciando Spark Streaming Job..."
docker exec -d spark-master bash -c "
/opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /opt/spark/data/proyecto/streaming_job.py
"

echo "4) Iniciando Streamlit Dashboard..."
docker exec -d jupyter bash -c "
streamlit run /home/jovyan/work/data/proyecto/streamlit_app.py \
  --server.port=8501 \
  --server.address=0.0.0.0
"

echo "=== ✔ Mini-SIEM corriendo en http://localhost:8501 ==="
