import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def get_meter_data(num=1000):
    np.random.seed(42)

    users = np.random.randint(1, 201, size=num)
    meters = np.random.randint(1, 501, size=num)
    
    # base load
    cons = np.random.uniform(0, 50, size=num)
    
    # current should scale with cons roughly
    amps = (cons / 50) * 20 + np.random.normal(0, 2, size=num)
    
    # spikes
    spikes_amp = np.random.choice(num, size=int(num * 0.08), replace=False)
    amps[spikes_amp] = np.random.uniform(25.1, 30.0, size=len(spikes_amp))
    amps = np.clip(amps, 0.0, 30.0)

    # volts usually around 230
    volts = np.random.normal(230, 5, size=num)
    
    # overvoltage spikes
    spikes_v = np.random.choice(num, size=int(num * 0.12), replace=False)
    volts[spikes_v] = np.random.uniform(245.1, 250.0, size=len(spikes_v))
    volts = np.clip(volts, 210.0, 250.0)

    start = datetime.now() - timedelta(days=30)
    times = [start + timedelta(days=np.random.uniform(0, 30)) for _ in range(num)]
    
    # determine fault state
    faults = ((volts > 245) | (amps > 25)).astype(int)

    df = pd.DataFrame({
        'user_id': users,
        'meter_id': meters,
        'consumption': np.round(cons, 2),
        'voltage': np.round(volts, 2),
        'current': np.round(amps, 2),
        'timestamp': [ts.strftime('%Y-%m-%d %H:%M:%S') for ts in times],
        'fault': faults
    })
    
    df.sort_values(by='timestamp', inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df

if __name__ == "__main__":
    print("building dataset...")
    df = get_meter_data(1200)
    
    pct = (df['fault'].sum() / len(df)) * 100
    print(f"generated {len(df)} rows. fault rate is {pct:.1f}%")
    
    df.to_csv("smart_meter_data.csv", index=False)
    print("saved to csv")
