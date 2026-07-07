import os
import json
import pytest
import asyncio
from datetime import datetime, timezone

from core.message_broker import MessageBroker
from core.consensus_engine import ConsensusEngine
from core.audit_logger import AuditLogger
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
    broker = MessageBroker()
    queue = await broker.subscribe("test_topic")
    
    await broker.publish("test_topic", {"message": "hello"})
    
    msg = await queue.get()
    assert msg["message"] == "hello"
    
    await broker.unsubscribe("test_topic", queue)

def test_consensus_engine():
    """
    Test Dempster-Shafer consensus logic.
    """
    engine = ConsensusEngine()
    
    # 1. Test empty findings
    res = engine.combine_evidence([])
    assert res["verdict"] == "CLEAR"
    assert res["aggregate_risk_score"] == 0.0

    # 2. Test low confidence findings
    findings = [
        {"agent_name": "TM", "severity": "LOW", "confidence": 0.4},
        {"agent_name": "CS", "severity": "MEDIUM", "confidence": 0.3}
    ]
    res = engine.combine_evidence(findings)
    # Risk score should be moderate but clear
    assert res["aggregate_risk_score"] < 0.35
    assert res["verdict"] == "CLEAR"

    # 3. Test high confidence, high severity findings
    findings_escalate = [
        {"agent_name": "TM", "severity": "HIGH", "confidence": 0.9},
        {"agent_name": "CS", "severity": "CRITICAL", "confidence": 0.8}
    ]
    res_esc = engine.combine_evidence(findings_escalate)
    assert res_esc["aggregate_risk_score"] >= 0.65
    assert res_esc["verdict"] == "ESCALATE"

def test_audit_logger(tmp_path):
    """
    Test WORM cryptographic audit log creation and validation.
    """
    log_file = tmp_path / "audit_chain.jsonl"
    logger = AuditLogger(log_path=str(log_file))
    
    # Create some mock events
    logger.log_event("TEST_EVENT_1", {"foo": "bar"})
    logger.log_event("TEST_EVENT_2", {"bar": "baz"})
    
    # Verify chain is intact
    is_valid, last_idx, last_hash = logger.verify_chain()
    assert is_valid is True
    assert last_idx == 2  # Genesis + event 1 + event 2
    
    # Tamper with the log file
    with open(str(log_file), "r") as f:
        lines = f.readlines()
    
    # Let's modify block index 1 content
    corrupted_block = json.loads(lines[1])
    corrupted_block["data"]["foo"] = "tampered!"
    lines[1] = json.dumps(corrupted_block) + "\n"
    
    with open(str(log_file), "w") as f:
        f.writelines(lines)
        
    # Re-verify and verify it catches the tampering
    is_valid_tampered, _, _ = logger.verify_chain()
    assert is_valid_tampered is False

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
    broker = MessageBroker()
    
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
