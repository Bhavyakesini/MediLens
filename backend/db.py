import psycopg2

def get_connection():
    return psycopg2.connect(
        host="localhost",
        port="5432",
        database="medilens",
        user="postgres",
        password="Kesini@95"  # <-- CHANGE THIS
    )
