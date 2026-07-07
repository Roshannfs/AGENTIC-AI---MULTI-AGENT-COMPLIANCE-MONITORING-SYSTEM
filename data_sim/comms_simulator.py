import pandas as pd
from datetime import datetime
import uuid

def generate_comms_stream():
    """Generates a batch of internal and external communications."""
    comms = [
        {
            "msg_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "employee_id": "EMP-402",
            "channel": "Bloomberg_Chat",
            "text": "Can we get a price check on 10k shares of AAPL?"
        },
        {
            "msg_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "employee_id": "EMP-819",
            "channel": "Work_Email",
            "text": "Attached is the Q3 prospectus for the new fund."
        },
        # --- THE INJECTED VIOLATION (CS-13) ---
        {
            "msg_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "employee_id": "EMP-402", # Same trader from earlier
            "channel": "Work_Email",
            "text": "The compliance team is monitoring this thread too closely. Don't reply here, just hit me up on my personal WhatsApp to discuss the allocation strategy. 📱"
        }
    ]
    return pd.DataFrame(comms)

mock_comms_stream = generate_comms_stream()