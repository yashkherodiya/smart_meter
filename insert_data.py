import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

def init_db():
    load_dotenv()
    
    file_path = "smart_meter_data.csv"
    if not os.path.exists(file_path):
        print(f"err: {file_path} missing")
        return
        
    try:
        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=os.getenv("MYSQL_PORT", "3306"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", "")
        )
        
        if conn.is_connected():
            cur = conn.cursor()
            
            # setup db and table
            cur.execute("CREATE DATABASE IF NOT EXISTS smart_meter")
            cur.execute("USE smart_meter")
            
            table_sql = """
            CREATE TABLE IF NOT EXISTS meter_data (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                meter_id INT NOT NULL,
                consumption FLOAT NOT NULL,
                voltage FLOAT NOT NULL,
                current FLOAT NOT NULL,
                timestamp DATETIME NOT NULL,
                fault TINYINT(1) NOT NULL,
                UNIQUE KEY unique_reading (meter_id, timestamp)
            )
            """
            cur.execute(table_sql)
            
            df = pd.read_csv(file_path)
            
            insert_sql = """
            INSERT IGNORE INTO meter_data 
            (user_id, meter_id, consumption, voltage, current, timestamp, fault) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            records = list(df.itertuples(index=False, name=None))
            cur.executemany(insert_sql, records)
            conn.commit()
            
            print(f"done. added {cur.rowcount} records (skipped dupes)")
            
    except Exception as e:
        print("db error:", e)
    finally:
        if 'conn' in locals() and conn.is_connected():
            cur.close()
            conn.close()

if __name__ == "__main__":
    init_db()
