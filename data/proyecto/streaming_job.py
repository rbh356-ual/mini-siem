from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.ml import PipelineModel
from pyspark.ml.classification import RandomForestClassificationModel

# ============================================================
# 1. SparkSession
# ============================================================
spark = (
    SparkSession.builder
    .appName("SIEM-Streaming")
    .getOrCreate()
)

# ============================================================
# 2. Cargar pipeline y modelo
# ============================================================
pipeline_loaded = PipelineModel.load("/opt/spark/modelos/pipeline_model")
rf_loaded = RandomForestClassificationModel.load("/opt/spark/modelos/rf_model")

# ============================================================
# 3. Cargar schema desde parquet de entrenamiento
# ============================================================
df_schema = spark.read.parquet("/opt/spark/data/proyecto/data_siem/parquet_siem")
schema = df_schema.schema

# ============================================================
# 4. Leer stream desde Kafka
# ============================================================
raw_kafka = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "kafka:9093")
    .option("subscribe", "logs")
    .option("startingOffsets", "latest")
    .option("failOnDataLoss", "false")
    .load()
)

# Parseo JSON usando tu schema original
stream_df = raw_kafka.selectExpr("CAST(value AS STRING)")
stream_df = stream_df.select(from_json(col("value"), schema).alias("data")).select("data.*")

# Convertir timestamp
stream_df = stream_df.withColumn("timestamp", to_timestamp("timestamp"))

# ============================================================
# 5. Feature engineering
# ============================================================
stream_df = stream_df.withColumn(
    "is_high_risk_ip",
    when(col("ip_reputation_score") < 0.3, 1).otherwise(0)
)

stream_df = stream_df.withColumn(
    "packet_size_category",
    when(col("network_packet_size") < 500, "SMALL")
    .when(col("network_packet_size") < 1000, "MEDIUM")
    .otherwise("LARGE")
)

stream_df = stream_df.withColumn("hour_of_day", hour(col("timestamp")))

stream_df = stream_df.withColumn(
    "is_night",
    when((col("hour_of_day") >= 0) & (col("hour_of_day") <= 6), 1).otherwise(0)
)

stream_df = stream_df.withColumn(
    "is_privileged_port",
    when(col("dst_port") <= 1024, 1).otherwise(0)
)

stream_df = stream_df.withColumn(
    "is_attack_event",
    when(col("event_type").isin("DDOS", "MALWARE", "PORT_SCAN"), 1).otherwise(0)
)

# ============================================================
# 6. JOIN con blacklist
# ============================================================
blacklist = spark.read.csv(
    "/opt/spark/data/proyecto/data_siem/blacklist.csv",
    header=True
)

stream_df = stream_df.join(blacklist, stream_df.src_ip == blacklist.ip, "left")

# ============================================================
# 7. Limpiar columnas temporales
# ============================================================
cols_to_drop = [c for c in stream_df.columns if c.endswith("_idx") or c.endswith("_vec") or c == "features"]
stream_df = stream_df.drop(*cols_to_drop)

# ============================================================
# 8. Pipeline + modelo
# ============================================================
stream_features = pipeline_loaded.transform(stream_df)
stream_predictions = rf_loaded.transform(stream_features)

# ============================================================
# 9. Selección final
# ============================================================
output_cols = [
    "timestamp",
    "src_ip",
    "event_type",
    "severity",
    "is_attack_event",
    "prediction",
    "probability"
]

result_stream = stream_predictions.select(output_cols)

# ============================================================
# 10. Escritura ESTABLE en JSON (sin parquet, sin metadatos viejos)
# ============================================================
query = (
    result_stream.writeStream
    .format("json")
    .option("path", "/opt/spark/data/proyecto/output/logs_clean")
    .option("checkpointLocation", "/opt/spark/data/proyecto/output/checkpoint_clean")
    .outputMode("append")
    .start()
)

query.awaitTermination()
