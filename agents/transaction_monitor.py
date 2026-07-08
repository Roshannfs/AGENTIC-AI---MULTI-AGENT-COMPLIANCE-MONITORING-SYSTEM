import pandas as pd
import hashlib
import json

class TransactionMonitor:
    def __init__(self):
        self.agent_id = "TM-001"
        # CS-02 Parameters
        self.max_cancel_latency_ms = 500
        self.volume_anomaly_threshold = 1000 # Unusually large order size
        
    def analyze_window(self, df: pd.DataFrame):
        """
        Ingests a live rolling window of trade data.
        Returns a critical alert JSON if CS-02 Spoofing is detected.
        """
        # Ensure timestamp is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Step 1: Find massive orders that were CANCELLED
        places = df[df['action'] == 'PLACE']
        cancels = df[df['action'] == 'CANCEL']
        
        # Merge to find the lifespan of cancelled orders
        lifespans = pd.merge(places, cancels, on=['order_id', 'symbol', 'side', 'size'], suffixes=('_place', '_cancel'))
        lifespans['lifespan_ms'] = (lifespans['timestamp_cancel'] - lifespans['timestamp_place']).dt.total_seconds() * 1000
        
        # Filter for massive orders cancelled under 500ms
        spoof_candidates = lifespans[
            (lifespans['lifespan_ms'] <= self.max_cancel_latency_ms) & 
            (lifespans['size'] >= self.volume_anomaly_threshold)
        ]
        
        if spoof_candidates.empty:
            return None # Market looks normal
            
        # Step 2: Check for rapid execution on the OPPOSITE side
        for _, spoof in spoof_candidates.iterrows():
            opposite_side = 'BUY' if spoof['side'] == 'SELL' else 'SELL'
            cancel_time = spoof['timestamp_cancel']
            
            # Look for FILLED orders on the opposite side within 1 second after the cancel
            suspicious_fills = df[
                (df['action'] == 'FILL') & 
                (df['side'] == opposite_side) &
                (df['timestamp'] >= cancel_time) &
                (df['timestamp'] <= cancel_time + pd.Timedelta(seconds=1))
            ]
            
            if not suspicious_fills.empty:
                # We caught them. Generate the JSON Alert.
                return self._generate_alert(spoof, suspicious_fills)
                
        return None

    def _generate_alert(self, spoof_data, fill_data):
        """Constructs the strictly formatted JSON alert for the message broker."""
        alert_payload = {
            "message_id": hashlib.uuid4().hex,
            "sender_agent_id": self.agent_id,
            "message_type": "ALERT",
            "priority": 1, # CRITICAL ALERT
            "payload": {
                "violation_type": "Spoofing / Layering (CS-02)",
                "confidence_score": 0.96,
                "evidence": {
                    "fake_order_size": int(spoof_data['size']),
                    "fake_order_lifespan_ms": float(spoof_data['lifespan_ms']),
                    "executed_opposite_trade_id": fill_data.iloc[0]['order_id']
                },
                "applicable_regulations": ["Dodd-Frank Act Section 747", "CEA Section 4c(a)(5)", "CME Rule 575"]
            }
        }
        return json.dumps(alert_payload, indent=2)

# --- RUNNING THE PIPELINE ---
if __name__ == "__main__":
    from data_sim.trade_simulator import mock_data_stream
    tm_agent = TransactionMonitor()
    alert = tm_agent.analyze_window(mock_data_stream)

    if alert:
        print("\n--- TRANSACTION MONITOR ALERT TRIGGERED ---")
        print(alert)