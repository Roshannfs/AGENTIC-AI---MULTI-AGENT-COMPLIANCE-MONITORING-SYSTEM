import time
import json
from collections import defaultdict

class ConsensusEngine:
    def __init__(self, broker):
        self.broker = broker
        
        # Domain Authority Weights (W)
        self.authority_weights = {
            "TM": {"numbers": 1.0, "context": 0.2},
            "CS": {"numbers": 0.2, "context": 1.0},
            "RU": {"numbers": 0.5, "context": 0.8}
        }
        
        # Escalation Threshold (If final score < 0.75, suppress it)
        self.escalation_threshold = 0.75
        
        # Temporary memory to hold alerts for the same event
        self.active_conflicts = defaultdict(list)

    def process_incoming_alert(self, message):
        """Called when any agent publishes an alert to the broker."""
        payload = message['payload']
        trade_id = payload.get('evidence', {}).get('trade_id')
        
        if trade_id:
            self.active_conflicts[trade_id].append(message)
            self._evaluate_consensus(trade_id)

    def _evaluate_consensus(self, trade_id):
        """Runs the weighted Bayesian consensus algorithm."""
        alerts = self.active_conflicts[trade_id]
        
        # If only one agent has reported, we wait (or auto-escalate after a timeout)
        if len(alerts) < 2:
            return 
            
        print(f"\n[CONSENSUS ENGINE] Conflict detected on Trade {trade_id}. Resolving...")
        
        total_weighted_confidence = 0
        total_weight = 0
        
        for alert in alerts:
            agent = alert['sender_agent_id'].split('-')[0] # e.g., 'TM' from 'TM-001'
            confidence = alert['payload']['confidence_score']
            
            # Determine if this is a "numbers" or "context" dispute
            # (In a full system, this would be dynamically parsed from the violation type)
            domain = "context" if "Authorized" in alert['payload']['violation_type'] else "numbers"
            
            weight = self.authority_weights[agent][domain]
            
            # If an agent is arguing FOR authorization, their confidence lowers the escalation score
            if domain == "context":
                confidence = 1.0 - confidence
                
            total_weighted_confidence += (weight * confidence)
            total_weight += weight
            
        final_score = total_weighted_confidence / total_weight
        
        if final_score >= self.escalation_threshold:
            self._escalate_to_human(trade_id, final_score)
        else:
            self._suppress_false_positive(trade_id, final_score)

    def _escalate_to_human(self, trade_id, score):
        print(f"🚨 DECISION: ESCALATE. Final Risk Score: {score:.2f}")
        # Logic to route to the Human-in-the-Loop dashboard

    def _suppress_false_positive(self, trade_id, score):
        print(f"✅ DECISION: SUPPRESS (False Positive). Final Risk Score: {score:.2f}")
        # Logic to route to Audit Logger (CS-18 Requirement)