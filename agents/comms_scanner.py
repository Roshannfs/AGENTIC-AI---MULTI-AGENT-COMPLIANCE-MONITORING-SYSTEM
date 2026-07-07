import json
import hashlib
import re

class CommunicationScanner:
    def __init__(self, broker):
        self.agent_id = "CS-001"
        self.broker = broker
        
        # Tier 1: High-speed heuristic lexicons
        self.off_channel_keywords = [
            r"whatsapp", r"signal", r"personal (number|phone|email)", 
            r"text me", r"offline", r"delete this"
        ]
        
    def ingest_comms_stream(self, df):
        """Scans a batch of messages for compliance violations."""
        for _, msg in df.iterrows():
            # Step 1: Fast Regex Scanning
            if self._tier1_regex_scan(msg['text']):
                
                # Step 2: Slower LLM Intent Analysis (Simulated)
                intent_analysis = self._tier2_llm_analysis(msg['text'])
                
                if intent_analysis['is_violation']:
                    self._generate_alert(msg, intent_analysis)

    def _tier1_regex_scan(self, text):
        """Returns True if any suspicious keywords are found."""
        text_lower = str(text).lower()
        for pattern in self.off_channel_keywords:
            if re.search(pattern, text_lower):
                return True
        return False

    def _tier2_llm_analysis(self, text):
        """
        In production, this calls an LLM (e.g., Claude or GPT-4) with a strict prompt:
        'Analyze the following text for regulatory compliance violations regarding 
        off-channel communications. Return JSON.'
        """
        # Simulating the LLM returning a structured JSON response
        return {
            "is_violation": True,
            "violation_type": "Off-Channel Communication (CS-13)",
            "confidence": 0.92,
            "reasoning": "Employee explicitly requested moving a business conversation ('allocation strategy') to a personal, unmonitored device ('personal WhatsApp') to evade compliance monitoring."
        }

    def _generate_alert(self, msg_data, analysis):
        """Constructs the strictly formatted JSON alert for the message broker."""
        alert_payload = {
            "message_id": hashlib.uuid4().hex,
            "sender_agent_id": self.agent_id,
            "message_type": "ALERT",
            "priority": 2, # HIGH ALERT [cite: 409]
            "payload": {
                "violation_type": analysis['violation_type'],
                "confidence_score": analysis['confidence'],
                "employee_id": msg_data['employee_id'],
                "evidence": {
                    "original_text": msg_data['text'],
                    "llm_reasoning": analysis['reasoning']
                },
                "applicable_regulations": ["SEC Rule 17a-4", "FINRA Rule 3110"]
            }
        }
        
        print("\n[COMMS SCANNER] 🚨 NLP Intent Violation Detected! Publishing to Broker...")
        self.broker.publish("compliance_alerts", json.dumps(alert_payload))