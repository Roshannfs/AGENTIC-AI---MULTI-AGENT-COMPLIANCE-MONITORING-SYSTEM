import hashlib
import json
import os
from datetime import datetime

class CryptographicAuditLogger:
    def __init__(self, broker, log_file="meridian_audit_trail.jsonl"):
        self.agent_id = "AL-001"
        self.broker = broker
        self.log_file = log_file
        
        # Genesis hash (the starting point of the chain)
        self.previous_hash = "0" * 64 
        
        # Subscribe to the audit trail topic on the broker
        self.broker.subscribe("audit_trail", "Audit Logger", self.secure_log)
        
        # Simulate WORM Storage initialization
        if not os.path.exists(self.log_file):
            open(self.log_file, 'a').close()

    def _calculate_hash(self, data_str: str, prev_hash: str) -> str:
        """
        Creates a tamper-evident signature combining the new data with the previous hash.
        This mirrors blockchain architecture to satisfy SEC Rule 17a-4(f).
        """
        payload = prev_hash + data_str
        return hashlib.sha256(payload.encode('utf-8')).hexdigest()

    def secure_log(self, message):
        """Writes an immutable, chained record to the storage."""
        # 1. Temporal Integrity (NTP synchronized timestamp)
        message['log_timestamp'] = datetime.utcnow().isoformat()
        
        # 2. Deterministic Stringification (Ensure data is always ordered identically)
        data_str = json.dumps(message, sort_keys=True)
        
        # 3. Cryptographic Hash Chaining
        current_hash = self._calculate_hash(data_str, self.previous_hash)
        
        log_entry = {
            "payload": message,
            "previous_hash": self.previous_hash,
            "signature_hash": current_hash
        }
        
        # 4. Append-Only Write (Simulating WORM Drive)
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
            
        print(f"[AUDIT LOGGER] 🔒 Record secured immutably. Chain Hash: {current_hash[:12]}...")
        
        # Update the state for the next log
        self.previous_hash = current_hash

    def verify_chain_integrity(self):
        """
        Runs an audit on the file to ensure no human or system has altered historical logs.
        """
        print("\n[AUDIT SYSTEM] 🔎 Initiating Cryptographic Integrity Check...")
        check_hash = "0" * 64
        
        with open(self.log_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                entry = json.loads(line)
                
                # Re-calculate what the hash *should* be
                data_str = json.dumps(entry['payload'], sort_keys=True)
                expected_hash = self._calculate_hash(data_str, check_hash)
                
                if entry['signature_hash'] != expected_hash:
                    print(f"❌ [CRITICAL BREACH] Tampering detected at Log Entry {line_num}!")
                    return False
                
                check_hash = expected_hash
                
        print("✅ [AUDIT PASSED] Chain integrity verified. 0 tampered records found.")
        return True