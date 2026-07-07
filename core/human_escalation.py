import uuid
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List

logger = logging.getLogger("HumanEscalation")

class HumanEscalation:
    """
    Manages compliance escalations, enforces SLA response timers, routes alerts
    to compliance officers, and tracks resolution state.
    """
    def __init__(self, rules_config: Dict[str, Any]):
        # Default SLA configuration in case rules are missing
        self.sla_rules = rules_config.get("escalation_sla", {
            "CRITICAL": {"response_time_seconds": 900, "channels": ["SMS", "PAGER"]},
            "HIGH": {"response_time_seconds": 3600, "channels": ["EMAIL", "PAGER"]},
            "MEDIUM": {"response_time_seconds": 28800, "channels": ["EMAIL"]},
            "LOW": {"response_time_seconds": 86400, "channels": ["EMAIL"]}
        })
        self.active_escalations: Dict[str, Dict[str, Any]] = {}

    def escalate_incident(self, consensus_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Escalates an incident by creating an SLA ticket, registering deadlines, and routing.
        """
        incident_id = str(uuid.uuid4())
        entity_id = consensus_report.get("entity_id", "UNKNOWN")
        risk_score = consensus_report.get("aggregate_risk_score", 0.0)
        
        # Classify severity based on risk score
        if risk_score >= 0.85:
            severity = "CRITICAL"
        elif risk_score >= 0.70:
            severity = "HIGH"
        elif risk_score >= 0.50:
            severity = "MEDIUM"
        else:
            severity = "LOW"

        sla_info = self.sla_rules.get(severity, self.sla_rules["LOW"])
        duration = sla_info.get("response_time_seconds", 3600)
        channels = sla_info.get("channels", ["EMAIL"])

        triggered_at = datetime.now(timezone.utc)
        deadline = triggered_at + timedelta(seconds=duration)

        escalation_record = {
            "escalation_id": incident_id,
            "entity_id": entity_id,
            "entity_type": consensus_report.get("entity_type", "UNKNOWN"),
            "risk_score": risk_score,
            "severity": severity,
            "status": "PENDING",
            "triggered_at": triggered_at.isoformat(),
            "deadline": deadline.isoformat(),
            "channels_notified": channels,
            "notes": [],
            "resolved_at": None,
            "resolved_by": None
        }

        self.active_escalations[incident_id] = escalation_record

        # Simulate routing notification to channels
        for channel in channels:
            logger.warning(
                f"[ESCALATION ALERT] [{channel}] Incident {incident_id} created for entity '{entity_id}'! "
                f"Severity: {severity}, SLA Deadline: {deadline.strftime('%Y-%m-%d %H:%M:%S')} UTC"
            )

        return escalation_record

    def check_sla_breaches(self) -> List[Dict[str, Any]]:
        """
        Scans active, pending escalations to check if any have breached their SLA deadline.
        """
        now = datetime.now(timezone.utc)
        breached_incidents = []

        for inc_id, record in self.active_escalations.items():
            if record["status"] == "PENDING":
                deadline = datetime.fromisoformat(record["deadline"])
                if now > deadline:
                    record["status"] = "BREACHED"
                    logger.error(
                        f"[SLA BREACH ALERT] Incident {inc_id} (Entity: {record['entity_id']}, Severity: {record['severity']}) "
                        f"has breached its SLA deadline of {record['deadline']}!"
                    )
                    breached_incidents.append(record)
                    
        return breached_incidents

    def resolve_incident(self, incident_id: str, officer_id: str, resolution_notes: str) -> bool:
        """
        Resolves a pending/breached escalation.
        """
        if incident_id not in self.active_escalations:
            logger.error(f"Incident ID {incident_id} not found.")
            return False

        record = self.active_escalations[incident_id]
        if record["status"] in ["RESOLVED"]:
            logger.info(f"Incident {incident_id} is already resolved.")
            return True

        record["status"] = "RESOLVED"
        record["resolved_at"] = datetime.now(timezone.utc).isoformat()
        record["resolved_by"] = officer_id
        record["notes"].append({
            "timestamp": record["resolved_at"],
            "officer": officer_id,
            "comment": resolution_notes
        })

        logger.info(f"[ESCALATION RESOLVED] Incident {incident_id} for entity '{record['entity_id']}' resolved by Compliance Officer {officer_id}.")
        return True
