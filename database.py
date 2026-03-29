import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    return psycopg2.connect(
        "postgresql://postgres:IEuljuixBoCwqDXcipeHCrOhicnKRwbm@hopper.proxy.rlwy.net:21964/railway",
        connect_timeout=10
    )