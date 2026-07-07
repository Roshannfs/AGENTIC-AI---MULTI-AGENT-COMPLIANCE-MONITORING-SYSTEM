import pandas as pd
import time
import uuid
import random
from datetime import datetime, timedelta

def generate_spoofing_attack(start_time: datetime, symbol="CRUDE_OIL_FUT"):
    """
    Simulates CS-02: Massive fake SELL orders cancelled in <500ms, 
    followed by a real BUY order.
    """
    events = []
    
    # 1. Place massive fake SELL limit orders (The "Layering")
    fake_order_id = str(uuid.uuid4())
    events.append({
        "timestamp": start_time,
        "order_id": fake_order_id,
        "symbol": symbol,
        "action": "PLACE",
        "side": "SELL",
        "size": 5000, # Massive volume
        "price": 75.50
    })
    
    # 2. Cancel the massive orders 300ms later (Within the 200-500ms window)
    cancel_time = start_time + timedelta(milliseconds=300)
    events.append({
        "timestamp": cancel_time,
        "order_id": fake_order_id,
        "symbol": symbol,
        "action": "CANCEL",
        "side": "SELL",
        "size": 5000,
        "price": 75.50
    })
    
    # 3. Rapid execution on the opposite side (The real BUY)
    exec_time = cancel_time + timedelta(milliseconds=50)
    events.append({
        "timestamp": exec_time,
        "order_id": str(uuid.uuid4()),
        "symbol": symbol,
        "action": "FILL", # Executed trade
        "side": "BUY",
        "size": 50, # Small, real volume
        "price": 75.45 # Benefiting from the artificially lowered price
    })
    
    return pd.DataFrame(events)

# Generate a 1-second rolling window of data
now = datetime.utcnow()
mock_data_stream = generate_spoofing_attack(now)
print("--- RAW DATA STREAM INJECTED ---")
print(mock_data_stream.to_string(index=False))