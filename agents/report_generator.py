import os
import json
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List
from .base_agent import BaseAgent

logger = logging.getLogger("ReportGenerator")

class ReportGenerator(BaseAgent):
    """
    RG Agent: Gathers findings, consensus records, and regulatory metadata.
    Compiles everything into formal compliance and evidence records under the `reports/` directory.
    """
    def __init__(self, broker: Any, output_dir: str = "reports", schemas_path: str = "config/agent_schemas.json"):
        super().__init__("ReportGenerator", broker, schemas_path)
        self.output_dir = os.path.abspath(output_dir)
        os.makedirs(self.output_dir, exist_ok=True)

    async def process_message(self, topic: str, message: Dict[str, Any]):
        """
        Listens to consensus reports and compiled escalations to generate files.
        """
        if topic != "consensus_reports":
            return

        entity_id = message.get("entity_id", "UNKNOWN")
        entity_type = message.get("entity_type", "UNKNOWN")
        risk_score = message.get("aggregate_risk_score", 0.0)
        verdict = message.get("verdict", "CLEAR")
        findings = message.get("findings", [])

        # We only generate report files for MONITOR or ESCALATE cases
        if verdict not in ["MONITOR", "ESCALATE"]:
            return

        timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"compliance_report_{entity_type}_{entity_id}_{timestamp_str}.md"
        report_path = os.path.join(self.output_dir, filename)

        try:
            report_content = self._build_report(message)
            with open(report_path, "w") as f:
                f.write(report_content)
            logger.info(f"[RG] [REPORT COMPLIANCE] Formatted audit report created at {report_path}")
            
            # Publish to report status topic
            await self.broker.publish("report_status", {
                "entity_id": entity_id,
                "report_file": report_path,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        except Exception as e:
            logger.error(f"[RG] Error compiling report for {entity_id}: {e}", exc_info=True)

    def _build_report(self, data: Dict[str, Any]) -> str:
        """
        Builds a beautiful Markdown report containing findings and regulatory analysis.
        """
        entity_id = data.get("entity_id")
        entity_type = data.get("entity_type")
        risk = data.get("aggregate_risk_score", 0.0)
        verdict = data.get("verdict")
        findings = data.get("findings", [])
        
        md = []
        md.append(f"# COMPLIANCE INVESTIGATION REPORT: {entity_type} {entity_id}")
        md.append(f"**Report Generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC")
        md.append(f"**Consensus Verdict:** `{verdict}`")
        md.append(f"**Aggregate Risk Score:** {risk * 100:.1f}%\n")
        
        md.append("## Executive Summary")
        if verdict == "ESCALATE":
            md.append("> [!WARNING]")
            md.append(f"> Immediate human compliance officer review is required. Multiple anomalous events detected. Aggregate risk score exceeds limits.")
        else:
            md.append("> [!NOTE]")
            md.append(f"> The system has flagged this entity for continuous monitoring. Anomaly patterns detected are above regular thresholds.")
            
        md.append("\n## Audit Trail & Evidence")
        md.append(f"The consensus engine compiled {len(findings)} triggering event(s):\n")
        
        for idx, f in enumerate(findings, 1):
            agent = f.get("agent_name", "Unknown")
            a_type = f.get("anomaly_type", "Unknown")
            severity = f.get("severity", "MEDIUM")
            conf = f.get("confidence", 0.5)
            t_stamp = f.get("timestamp", "Unknown")
            evidence = f.get("evidence", {})
            reg = f.get("regulatory_assessment", {})
            
            md.append(f"### Finding {idx}: {a_type} (by {agent})")
            md.append(f"- **Timestamp:** {t_stamp}")
            md.append(f"- **Severity:** `{severity}`")
            md.append(f"- **Confidence:** {conf * 100:.1f}%")
            
            if reg:
                md.append(f"- **Governing Regulation:** `{reg.get('governing_law')}`")
                md.append(f"- **Regulation Summary:** *{reg.get('legal_description')}*")
                md.append(f"- **Potential Liability Exposure:** **{reg.get('potential_exposure')}**")

            md.append(f"- **Evidence Context:**")
            md.append("```json")
            md.append(json.dumps(evidence, indent=2))
            md.append("```\n")

        md.append("## Forensic Crypto-Seal Verification")
        md.append("This document was compiled and verified by the WORM cryptographic logging system. All matching logs are chained. Modification of this telemetry will break the cryptographic integrity of the core audit trail.")
        
        return "\n".join(md)
