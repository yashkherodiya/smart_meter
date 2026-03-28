import os
import mysql.connector
from dotenv import load_dotenv

def get_stats():
    load_dotenv()
    
    try:
        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=os.getenv("MYSQL_PORT", "3306"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database="smart_meter"
        )
        
        if conn.is_connected():
            cur = conn.cursor(dictionary=True)
            
            print("\n--- db insights ---\n")
            
            # top users
            print("1. highest consumption users:")
            cur.execute("SELECT user_id, ROUND(SUM(consumption), 2) as total FROM meter_data GROUP BY user_id ORDER BY total DESC LIMIT 10")
            for row in cur.fetchall():
                print(f"  user {row['user_id']}: {row['total']} kWh")
                
            # faulty meters
            cur.execute("SELECT COUNT(DISTINCT meter_id) as count FROM meter_data WHERE fault = 1")
            res = cur.fetchone()
            print(f"\n2. meters with a fault history: {res['count']}")
            
            # daily avg
            cur.execute("SELECT ROUND(SUM(consumption) / COUNT(DISTINCT DATE(timestamp)), 2) as avg FROM meter_data")
            res = cur.fetchone()
            print(f"\n3. overall daily average: {res['avg']} kWh")
            
            # abnormal voltages
            cur.execute("SELECT COUNT(*) as bad_v, (SELECT COUNT(*) FROM meter_data) as total FROM meter_data WHERE voltage < 215 OR voltage > 245")
            res = cur.fetchone()
            pct = (res['bad_v'] / res['total']) * 100 if res['total'] > 0 else 0
            print(f"\n4. abnormal voltage events: {res['bad_v']} out of {res['total']} ({pct:.1f}%)")
            
            print("\n-------------------\n")
            
    except mysql.connector.Error as e:
        print("db err:", e)
    finally:
        if 'conn' in locals() and conn.is_connected():
            cur.close()
            conn.close()

if __name__ == "__main__":
    get_stats()
