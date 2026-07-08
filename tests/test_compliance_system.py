import os
import json
import pytest
import asyncio
import time
from datetime import datetime, timezone
from unittest.mock import MagicMock

# Import actual core components
from core.message_broker import ComplianceMessageBroker
from core.consensus_engine import ConsensusEngine
from core.audit_logger import CryptographicAuditLogger
from core.human_escalation import HumanEscalation
from agents.base_agent import BaseAgent

# Mock Agent for testing
class MockAgent(BaseAgent):
    def __init__(self, broker, schemas_path="config/agent_schemas.json"):
        super().__init__("MockAgent", broker, schemas_path)
        self.received_messages = []

    async def process_message(self, topic: str, message: dict):
        self.received_messages.append((topic, message))

@pytest.mark.asyncio
async def test_message_broker():
    """
    Test broker pub/sub mechanics.
    """
    broker = ComplianceMessageBroker()
    received = []
    
    def callback(msg):
        received.append(msg)
        
    broker.subscribe("compliance_alerts", "Test Agent", callback)
    
    test_alert = {
        "message_id": "msg-1234",
        "sender_agent_id": "TM-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Spoofing",
            "confidence_score": 0.90,
            "evidence": {"trade_id": "TRD-01"}
        }
    }
    
    broker.publish("compliance_alerts", json.dumps(test_alert))
    
    # Wait for the delivery thread to deliver the message
    await asyncio.sleep(0.2)
    
    assert len(received) == 1
    assert received[0]["message_id"] == "msg-1234"
    assert received[0]["payload"]["violation_type"] == "Spoofing"

def test_consensus_engine():
    """
    Test Bayesian consensus routing based on domain authority weights.
    """
    broker = MagicMock()
    engine = ConsensusEngine(broker)
    
    # Mock routing methods to check outcomes
    escalations = []
    suppressions = []
    
    engine._escalate_to_human = lambda trade_id, score: escalations.append((trade_id, score))
    engine._suppress_false_positive = lambda trade_id, score: suppressions.append((trade_id, score))
    
    # Scenario 1: TM (weight 1.0) and CS (weight 0.2) report high confidence violations.
    # Expected weighted score should exceed the 0.75 threshold.
    tm_alert = {
        "message_id": "1",
        "sender_agent_id": "TM-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Price Anomaly",
            "confidence_score": 0.85,
            "evidence": {"trade_id": "TRD-CONSENSUS-1"}
        }
    }
    cs_alert = {
        "message_id": "2",
        "sender_agent_id": "CS-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Collusion",
            "confidence_score": 0.90,
            "evidence": {"trade_id": "TRD-CONSENSUS-1"}
        }
    }
    
    # Processing first alert (should wait for consensus)
    engine.process_incoming_alert(tm_alert)
    assert len(escalations) == 0
    assert len(suppressions) == 0
    
    # Processing second alert (resolves consensus)
    engine.process_incoming_alert(cs_alert)
    assert len(escalations) == 1
    trade_id, score = escalations[0]
    assert trade_id == "TRD-CONSENSUS-1"
    # Weighted math: (1.0 * 0.85 + 0.2 * 0.90) / (1.0 + 0.2) = 1.03 / 1.2 = 0.858 >= 0.75
    assert score == pytest.approx(0.8583, rel=1e-3)
    
    # Scenario 2: High confidence of authorization (context domain).
    # Since it's a context domain, "Authorized" is in the violation_type, which flips the confidence.
    # Score should be lower and cause suppression.
    tm_alert_2 = {
        "message_id": "3",
        "sender_agent_id": "TM-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Authorized Action",
            "confidence_score": 0.95, # high confidence it IS authorized, i.e., not a violation
            "evidence": {"trade_id": "TRD-CONSENSUS-2"}
        }
    }
    cs_alert_2 = {
        "message_id": "4",
        "sender_agent_id": "CS-001",
        "message_type": "ALERT",
        "priority": 1,
        "payload": {
            "violation_type": "Authorized Chat",
            "confidence_score": 0.90, # high confidence it IS authorized
            "evidence": {"trade_id": "TRD-CONSENSUS-2"}
        }
    }
    
    engine.process_incoming_alert(tm_alert_2)
    engine.process_incoming_alert(cs_alert_2)
    assert len(suppressions) == 1
    trade_id, score = suppressions[0]
    assert trade_id == "TRD-CONSENSUS-2"
    # Flipped confidence: TM_conf = 1 - 0.95 = 0.05, CS_conf = 1 - 0.90 = 0.10
    # Weighted: (0.2 * 0.05 + 1.0 * 0.10) / (0.2 + 1.0) = (0.01 + 0.10) / 1.2 = 0.11 / 1.2 = 0.0917 < 0.75
    assert score == pytest.approx(0.0917, rel=1e-3)

def test_audit_logger(tmp_path):
    """
    Test WORM cryptographic audit log creation and validation.
    """
    log_file = tmp_path / "meridian_audit_trail.jsonl"
    broker = ComplianceMessageBroker()
    logger = CryptographicAuditLogger(broker, log_file=str(log_file))
    
    # 1. Write mock events
    event1 = {
        "message_id": "msg-e1",
        "sender_agent_id": "TM-001",
        "message_type": "ALERT",
        "priority": 2,
        "payload": {"info": "first event"}
    }
    event2 = {
        "message_id": "msg-e2",
        "sender_agent_id": "CS-001",
        "message_type": "ALERT",
        "priority": 2,
        "payload": {"info": "second event"}
    }
    
    logger.secure_log(event1)
    logger.secure_log(event2)
    
    # Verify chain integrity
    assert logger.verify_chain_integrity() is True
    
    # 2. Tamper with the log file
    with open(str(log_file), "r") as f:
        lines = f.readlines()
        
    entry = json.loads(lines[1])
    entry["payload"]["payload"]["info"] = "tampered data" # Mutate data
    lines[1] = json.dumps(entry) + "\n"
    
    with open(str(log_file), "w") as f:
        f.writelines(lines)
        
    # Re-verify and ensure it catches the tampering
    assert logger.verify_chain_integrity() is False

def test_human_escalation():
    """
    Test human escalation routing and SLA enforcement.
    """
    rules = {
        "escalation_sla": {
            "CRITICAL": {"response_time_seconds": 1, "channels": ["SMS"]},
            "LOW": {"response_time_seconds": 3600, "channels": ["EMAIL"]}
        }
    }
    escalator = HumanEscalation(rules)
    
    report = {
        "entity_id": "trader_alpha",
        "entity_type": "TRADER",
        "aggregate_risk_score": 0.95,  # maps to CRITICAL
        "findings": []
    }
    
    record = escalator.escalate_incident(report)
    assert record["status"] == "PENDING"
    assert record["severity"] == "CRITICAL"
    assert record["entity_id"] == "trader_alpha"
    assert "SMS" in record["channels_notified"]
    
    # Wait for SLA timeout to test breach
    time.sleep(1.1)
    breaches = escalator.check_sla_breaches()
    assert len(breaches) == 1
    assert breaches[0]["status"] == "BREACHED"

    # Test resolution
    success = escalator.resolve_incident(record["escalation_id"], "compliance_officer_1", "Reviewed and cleared.")
    assert success is True
    assert record["status"] == "RESOLVED"
    assert record["resolved_by"] == "compliance_officer_1"

@pytest.mark.asyncio
async def test_base_agent_validation(tmp_path):
    """
    Test JSON schema validation methods in BaseAgent.
    """
    broker = ComplianceMessageBroker()
    
    # Create temp schemas file
    schemas_file = tmp_path / "agent_schemas.json"
    schemas_content = {
        "definitions": {
            "test_schema": {
                "type": "object",
                "properties": {
                    "field_str": {"type": "string"},
                    "field_int": {"type": "integer"},
                    "field_enum": {"type": "string", "enum": ["BUY", "SELL"]}
                },
                "required": ["field_str", "field_int"]
            }
        }
    }
    with open(str(schemas_file), "w") as f:
        json.dump(schemas_content, f)

    agent = MockAgent(broker, schemas_path=str(schemas_file))
    
    # Valid message
    valid_msg = {"field_str": "test", "field_int": 42, "field_enum": "BUY"}
    assert agent.validate_message("test_schema", valid_msg) is True
    
    # Invalid: missing required key
    invalid_missing = {"field_str": "test"}
    assert agent.validate_message("test_schema", invalid_missing) is False
    
    # Invalid: wrong type
    invalid_type = {"field_str": "test", "field_int": "not_an_int"}
    assert agent.validate_message("test_schema", invalid_type) is False

    # Invalid: enum constraint violation
    invalid_enum = {"field_str": "test", "field_int": 42, "field_enum": "HOLD"}
    assert agent.validate_message("test_schema", invalid_enum) is False
