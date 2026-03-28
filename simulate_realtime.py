import os
import time
import random
from datetime import datetime
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def connect_db():
    try:
        return mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=os.getenv("MYSQL_PORT", "3306"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database="smart_meter"
        )
    except Exception as e:
        print("db connection error:", e)
        return None

def start_sim():
    conn = connect_db()
    if not conn:
        print("db not connected. exiting.")
        return
        
    print("starting data stream... press ctrl+c to stop")
    
    try:
        cur = conn.cursor()
        
        while True:
            u_id = random.randint(1, 200)
            m_id = random.randint(1, 500)
            
            # semi-realistic values
            cons = round(random.uniform(10.0, 50.0), 2)
            amps = round((cons / 50) * 20 + random.uniform(-2, 2), 2)
            amps = max(0.0, min(amps, 30.0))
            volts = round(random.normalvariate(230, 5), 2)
            volts = max(210.0, min(volts, 250.0))
            
            # random faults ~15% of the time
            if random.random() < 0.15:
                if random.random() > 0.5:
                    volts = round(random.uniform(246.0, 250.0), 2)
                else:
                    amps = round(random.uniform(26.0, 30.0), 2)
            
            fault = 1 if volts > 245 or amps > 25 else 0
            ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            sql = "INSERT IGNORE INTO meter_data (user_id, meter_id, consumption, voltage, current, timestamp, fault) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            cur.execute(sql, (u_id, m_id, cons, volts, amps, ts, fault))
            conn.commit()
            
            state = "FAULT!" if fault == 1 else "ok"
            print(f"[{ts}] push -> node: {u_id} | {cons}kWh | {volts}V | {amps}A | ({state})")
            
            time.sleep(3.0)
            
    except KeyboardInterrupt:
        print("\nstopped")
    except Exception as e:
        print("crash:", e)
    finally:
        if 'conn' in locals() and conn.is_connected():
            cur.close()
            conn.close()

if __name__ == '__main__':
    start_sim()
