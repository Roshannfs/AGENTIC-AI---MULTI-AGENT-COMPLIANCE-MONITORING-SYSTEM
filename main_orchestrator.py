import time
import json
import hashlib
import uuid
from datetime import datetime

# Import our custom core components
from core.message_broker import ComplianceMessageBroker
from core.audit_logger import CryptographicAuditLogger
from core.consensus_engine import ConsensusEngine

# ==========================================
# 1. BOOT THE CORE INFRASTRUCTURE
# ==========================================
print("\n[SYSTEM] Booting Meridian Global Bank Multi-Agent Architecture...")
broker = ComplianceMessageBroker()
audit_logger = CryptographicAuditLogger(broker)
consensus_engine = ConsensusEngine(broker)

# Subscribe the Consensus Engine to listen to all alerts
broker.subscribe("compliance_alerts", "Consensus Engine", consensus_engine.process_incoming_alert)

# Subscribe a mock Report Generator (RG) to handle the final escalation
def report_generator_escalation_handler(message):
    print("\n[REPORT GENERATOR] 🚨 MULTI-AGENT ESCALATION RECEIVED!")
    print(f"--> Compiling SAR for Trade ID: {message['payload']['trade_id']}")
    print(f"--> Formatting Board-Level Risk Report for CCO...")
    # Send final report to Audit Logger
    broker.publish("audit_trail", json.dumps(message))

broker.subscribe("escalation_queue", "Report Generator (RG)", report_generator_escalation_handler)

# Override the Consensus Engine's internal escalation to route to our RG
def route_to_rg(trade_id, score):
    # Grab the evidence directly from the engine's active memory
    evidence_list = consensus_engine.active_conflicts[trade_id]
    
    escalation_payload = {
        "message_id": uuid.uuid4().hex,
        "sender_agent_id": "CONSENSUS",
        "message_type": "ESCALATION",
        "priority": 1,
        "payload": {
            "trade_id": trade_id,
            "final_risk_score": score,
            "decision": "CRITICAL ESCALATION",
            "evidence_chain": evidence_list
        }
    }
    broker.publish("escalation_queue", json.dumps(escalation_payload))

consensus_engine._escalate_to_human = route_to_rg


# ==========================================
# 2. AUTOMATED CS-20 TEST SEQUENCE
# ==========================================
def run_automated_cs20_test(broker):
    target_trade_id = "TRD-CS20-9942"
    print("\n[SYSTEM] Injecting CS-20 Trade-Based Money Laundering Stream...")
    
    # 🔴 Agent 1: Transaction Monitor catches the math anomaly
    tm_alert = {
        "message_id": uuid.uuid4().hex,
        "sender_agent_id": "TM-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Price Anomaly / Routing Anomaly",
            "confidence_score": 0.88,
            "evidence": {"trade_id": target_trade_id, "anomaly": "Letters of credit 300% above market value. 5 intermediary banks."}
        }
    }
    broker.publish("compliance_alerts", json.dumps(tm_alert))
    time.sleep(0.5)

    # 🔴 Agent 2: Communication Scanner catches the intent
    cs_alert = {
        "message_id": uuid.uuid4().hex,
        "sender_agent_id": "CS-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Compliance Override / Collusion",
            "confidence_score": 0.95,
            "evidence": {"trade_id": target_trade_id, "chat_log": "RM overrode compliance screening flags twice."}
        }
    }
    broker.publish("compliance_alerts", json.dumps(cs_alert))
    time.sleep(0.5)

    # 🔴 Agent 3: Regulatory Tracker catches the jurisdiction update
    ru_alert = {
        "message_id": uuid.uuid4().hex,
        "sender_agent_id": "RU-001",
        "message_type": "ALERT",
        "priority": 2,
        "payload": {
            "violation_type": "Sanctions / EDD Violation",
            "confidence_score": 0.99,
            "evidence": {"trade_id": target_trade_id, "rule": "Beneficiary country added to EDD list 2 weeks ago."}
        }
    }
    broker.publish("compliance_alerts", json.dumps(ru_alert))
    time.sleep(2) # Wait for async processing


# ==========================================
# 3. MANUAL ENTRY MODE (CLI)
# ==========================================
def manual_entry_mode(broker):
    print("\n" + "="*50)
    print(" 🛠️ ENTERING INTERACTIVE TESTING MODE")
    print("="*50)
    
    while True:
        print("\nWhat would you like to do?")
        print("1. Inject a Manual Trade (Test TM Spoofing Thresholds)")
        print("2. Inject an Employee Chat (Test CS Intent Parsing)")
        print("3. Run the Automated CS-20 Money Laundering Test")
        print("4. Exit System & Verify Audit Logs")
        
        choice = input("\nSelect (1/2/3/4): ")
        
        if choice == '1':
            try:
                size = int(input("Enter Order Size (Volume): "))
                cancel_ms = int(input("Enter Time-to-Cancel in milliseconds (e.g., 300): "))
                
                # Construct a raw trade payload
                manual_trade = {
                    "message_id": uuid.uuid4().hex,
                    "sender_agent_id": "MANUAL_ENTRY_TM",
                    "message_type": "ALERT", 
                    "priority": 1,
                    "payload": {
                        "violation_type": "Manual Trade Entry",
                        "confidence_score": 0.99 if (size >= 1000 and cancel_ms <= 500) else 0.10,
                        "evidence": {
                            "trade_id": f"TRD-MANUAL-{uuid.uuid4().hex[:4]}",
                            "fake_order_size": size,
                            "fake_order_lifespan_ms": cancel_ms
                        }
                    }
                }
                print("\n[SYSTEM] Injecting trade into broker...")
                broker.publish("compliance_alerts", json.dumps(manual_trade))
                time.sleep(1) # Let async logs catch up before drawing menu again
            except ValueError:
                print("Invalid input. Please enter numbers.")
            
        elif choice == '2':
            msg_text = input("Enter the employee's chat message: ")
            
            # Construct a raw comm payload
            manual_comm = {
                "message_id": uuid.uuid4().hex,
                "sender_agent_id": "MANUAL_ENTRY_CS",
                "message_type": "ALERT",
                "priority": 2,
                "payload": {
                    "violation_type": "Manual Comm Entry",
                    "confidence_score": 0.95 if any(word in msg_text.lower() for word in ["whatsapp", "personal", "text me", "offline"]) else 0.10,
                    "evidence": {
                        "trade_id": f"TRD-MANUAL-{uuid.uuid4().hex[:4]}",
                        "original_text": msg_text
                    }
                }
            }
            print("\n[SYSTEM] Injecting communication into broker...")
            broker.publish("compliance_alerts", json.dumps(manual_comm))
            time.sleep(1) # Let async logs catch up before drawing menu again
            
        elif choice == '3':
            run_automated_cs20_test(broker)
            
        elif choice == '4':
            print("\n[SYSTEM] Shutting down...")
            print("="*50)
            audit_logger.verify_chain_integrity()
            break
        else:
            print("Invalid selection.")

# ==========================================
# 4. START THE SYSTEM
# ==========================================
if __name__ == "__main__":
    manual_entry_mode(broker)