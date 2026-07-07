import json
import threading
import queue
from datetime import datetime

class ComplianceMessageBroker:
    def __init__(self):
        # The Pub/Sub Topics our agents will use to communicate
        self.topics = {
            "compliance_alerts": [],
            "regulatory_updates": [],
            "audit_trail": [],
            "agent_heartbeats": [],
            "escalation_queue": []   # <-- Add this line!
        }
        
        # Dead Letter Queue for failed or malformed messages
        self.dead_letter_queue = queue.Queue()
        self.logger_lock = threading.Lock()

    def subscribe(self, topic: str, subscriber_name: str, callback_function):
        """Allows an agent to listen to a specific topic."""
        if topic in self.topics:
            self.topics[topic].append({"name": subscriber_name, "callback": callback_function})
            print(f"[BROKER] {subscriber_name} successfully subscribed to '{topic}'")
        else:
            raise ValueError(f"Topic '{topic}' does not exist in the broker.")

    def publish(self, topic: str, message_json: str):
        """Validates and routes the message to all subscribed agents asynchronously."""
        try:
            # 1. Strict Schema Validation
            msg_dict = json.loads(message_json)
            self._validate_message_schema(msg_dict)
            
            # 2. Route the message based on priority
            if topic in self.topics:
                subscribers = self.topics[topic]
                if not subscribers:
                    print(f"[BROKER WARNING] Message published to '{topic}' but there are no subscribers.")
                
                for sub in subscribers:
                    # Spawn a thread to simulate asynchronous delivery (non-blocking)
                    threading.Thread(
                        target=self._deliver_message, 
                        args=(sub['callback'], msg_dict, sub['name'])
                    ).start()
                    
            return True

        except Exception as e:
            # 3. Route to Dead Letter Queue on failure (never lose financial data)
            print(f"[BROKER ERROR] Failed to process message. Routing to DLQ. Error: {e}")
            self.dead_letter_queue.put({"error": str(e), "raw_message": message_json, "timestamp": str(datetime.utcnow())})
            return False

    def _deliver_message(self, callback, message, subscriber_name):
        """Executes the delivery to the agent's callback."""
        try:
            callback(message)
        except Exception as e:
            print(f"[BROKER DELIVERY FAILED] Could not deliver to {subscriber_name}: {e}")
            self.dead_letter_queue.put(message)

    def _validate_message_schema(self, msg_dict: dict):
        """Enforces the strict inter-agent communication protocol."""
        required_fields = ["message_id", "sender_agent_id", "message_type", "priority", "payload"]
        for field in required_fields:
            if field not in msg_dict:
                raise KeyError(f"Invalid Schema: Missing required field '{field}'")
        
        # Priority must be 1 (CRITICAL) to 5 (INFORMATIONAL)
        if not (1 <= msg_dict.get("priority", 0) <= 5):
            raise ValueError("Invalid Schema: Priority must be between 1 and 5.")