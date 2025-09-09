# viztoatlas/scripts/helper.py

import dateutil.parser

def get_connection_type_name(connection_type: str) -> str:
    """
    Maps DataViz connection types to a standardized naming convention.
    This mapping can be extended as needed.
    """
    connection_type_map = {
        "Hive": "hive",
        "hyve": "hive",
        "Impala": "impala",
        "impyla": "impala",
        "MySQL": "mysql",
        "PostgreSQL": "postgresql",
        "BigQuery": "gcp_bigquery",
        "Spark": "spark",
        "spyrk": "spark",
        "SparkSQL": "spark"
    }

    return connection_type_map.get(connection_type, "rdbms")


def to_epoch_milliseconds(iso_timestamp: str):
    """
    Converts an ISO 8601 timestamp string to Unix epoch milliseconds.
    Returns None if the input is None or cannot be parsed.
    """
    if not iso_timestamp:
        return None
    try:
        dt_object = dateutil.parser.parse(iso_timestamp)
        return int(dt_object.timestamp() * 1000)
    except Exception:
        return None