import logging
from typing import Dict, Any, List
from .base_agent import BaseAgent

logger = logging.getLogger("RegulatoryTracker")

class RegulatoryTracker(BaseAgent):
    """
    RU Agent: Tracks regulatory rules (FINRA, SEC) and performs impact assessments
    on raw anomaly findings. Enriches findings with regulatory codes and descriptions.
    """
    def __init__(self, broker: Any, rules_config: Dict[str, Any], schemas_path: str = "config/agent_schemas.json"):
        super().__init__("RegulatoryTracker", broker, schemas_path)
        
        # Rulebook database matching anomaly types to statutory codes
        self.regulation_database = {
            "WASH_TRADING": {
                "rule_code": "FINRA Rule 5210 / SEC Section 9(a)(1)",
                "description": "Prohibits transactions which involve no change in beneficial ownership to create false or misleading appearance of active trading.",
                "fine_potential": "Up to $5,000,000 and bars from industry",
                "severity_modifier": 1.1
            },
            "HIGH_FREQUENCY_BURST": {
                "rule_code": "MiFID II RTS 25 / SEC Rule 15c3-5",
                "description": "Requires risk controls on high-frequency algorithmic trading to prevent market disruption and coordinate capacity.",
                "fine_potential": "Varies; systemic review",
                "severity_modifier": 1.0
            },
            "PROHIBITED_COMMUNICATION_LEXICON": {
                "rule_code": "SEC Rule 10b-5 / Exchange Act Section 10(b)",
                "description": "Prohibits employment of manipulative and deceptive devices, including sharing of non-public material information (insider trading).",
                "fine_potential": "Civil penalties up to 3x profit gained/loss avoided; criminal prosecution",
                "severity_modifier": 1.2
            },
            "SUSPICIOUS_COLLUSIVE_SENTIMENT": {
                "rule_code": "FINRA Rule 2010",
                "description": "Requires observing high standards of commercial honor and just and equitable principles of trade.",
                "fine_potential": "Disciplinary action, suspension",
                "severity_modifier": 1.0
            }
        }

    async def process_message(self, topic: str, message: Dict[str, Any]):
        """
        Listens to 'agent_findings' and performs regulatory impact assessment.
        """
        if topic != "agent_findings":
            return

        anomaly_type = message.get("anomaly_type")
        reg_info = self.regulation_database.get(anomaly_type)
        
        if not reg_info:
            logger.debug(f"[RU] No regulatory mapping found for anomaly type: {anomaly_type}")
            # Forward as is to enriched findings
            await self.broker.publish("enriched_findings", message)
            return

        # Perform regulatory enrichment
        enriched_message = message.copy()
        enriched_message["regulatory_assessment"] = {
            "governing_law": reg_info["rule_code"],
            "legal_description": reg_info["description"],
            "potential_exposure": reg_info["fine_potential"]
        }
        
        # Adjust confidence/severity based on regulatory modifier
        orig_confidence = message.get("confidence", 0.5)
        enriched_message["confidence"] = min(1.0, round(orig_confidence * reg_info["severity_modifier"], 2))

        logger.info(
            f"[RU] [REGULATION TRACKED] Enriched finding for {message['entity_id']} with code {reg_info['rule_code']}. "
            f"Confidence adjusted from {orig_confidence} to {enriched_message['confidence']}"
        )

        await self.broker.publish("enriched_findings", enriched_message)
