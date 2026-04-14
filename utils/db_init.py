import psycopg2
from db_config import DB_CONFIG, DB_NAME

def create_database_if_not_exists():
    try:
        conn = psycopg2.connect(dbname="postgres", **DB_CONFIG)
        conn.autocommit = True
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s;",
            (DB_NAME,)
        )
        exists = cursor.fetchone()
        if not exists:
            cursor.execute(f'CREATE DATABASE {DB_NAME};')
            print(f"Database '{DB_NAME}' created")
        else:
            print(f"ℹDatabase '{DB_NAME}' already exists")
        cursor.close()
        conn.close()

    except Exception as e:
        print("Error creating database:", e)
        exit(1)

def connect_target_db():
    try:
        conn = psycopg2.connect(dbname=DB_NAME, **DB_CONFIG)
        conn.autocommit = True
        print("Connected to target database")
        return conn
    except Exception as e:
        print("Connection failed:", e)
        exit(1)

def run_queries(cursor):
    queries = [

        # Enable UUID generation
        """
        CREATE EXTENSION IF NOT EXISTS "pgcrypto";
        """,

        # Agents table
        """
        CREATE TABLE IF NOT EXISTS agents (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            name VARCHAR(255) NOT NULL,
            type VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # Status logs table
        """
        CREATE TABLE IF NOT EXISTS agent_status_logs (
            id SERIAL PRIMARY KEY,
            agent_id UUID REFERENCES agents(id) ON DELETE CASCADE,
            status VARCHAR(50) NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # Indexes
        """
        CREATE INDEX IF NOT EXISTS idx_agent_id
        ON agent_status_logs(agent_id);
        """,

        """
        CREATE INDEX IF NOT EXISTS idx_status_timestamp
        ON agent_status_logs(timestamp);
        """
    ]

    for i, query in enumerate(queries):
        try:
            cursor.execute(query)
            print(f"✅ Query {i+1} executed")
        except Exception as e:
            print(f"❌ Query {i+1} failed:", e)

def main():
    create_database_if_not_exists()
    conn = connect_target_db()
    cursor = conn.cursor()

    print("🚀 Initializing database...")
    run_queries(cursor)

    cursor.close()
    conn.close()
    print("🎉 Database setup complete!")

# if __name__ == "__main__":
#     main()