import json
import os
import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

logger = logging.getLogger("BaseAgent")

class BaseAgent(ABC):
    """
    Abstract base class for all AI compliance agents. Handles lifecycle,
    broker registration, JSON schema validation, and logging.
    """
    def __init__(self, name: str, broker: Any, schemas_path: str = "config/agent_schemas.json"):
        self.name = name
        self.broker = broker
        self.schemas_path = os.path.abspath(schemas_path)
        self.schemas: Dict[str, Any] = {}
        self.running = False
        self._tasks: List[asyncio.Task] = []
        self._queues: Dict[str, asyncio.Queue] = {}
        
        self.load_schemas()

    def load_schemas(self):
        """
        Loads the strict validation schemas from the config file.
        """
        try:
            if os.path.exists(self.schemas_path):
                with open(self.schemas_path, "r") as f:
                    self.schemas = json.load(f).get("definitions", {})
                logger.info(f"[{self.name}] Loaded validation schemas successfully.")
            else:
                logger.warning(f"[{self.name}] Schemas file not found at {self.schemas_path}. Schema validation disabled.")
        except Exception as e:
            logger.error(f"[{self.name}] Error loading schemas: {e}")

    def validate_message(self, schema_name: str, message: Dict[str, Any]) -> bool:
        """
        Validates a message against a stored definition schema.
        Includes a robust fallback dictionary-based validation to ensure reliability.
        """
        schema = self.schemas.get(schema_name)
        if not schema:
            logger.debug(f"[{self.name}] Schema '{schema_name}' not found. Skipping validation.")
            return True

        # Fallback dictionary validation checks for required keys
        required_keys = schema.get("required", [])
        for key in required_keys:
            if key not in message:
                logger.warning(f"[{self.name}] Message validation failed. Missing required key '{key}' in schema '{schema_name}'.")
                return False

        # Additional type & constraint checks
        properties = schema.get("properties", {})
        for key, value in message.items():
            if key in properties:
                prop_type = properties[key].get("type")
                if prop_type == "string" and not isinstance(value, str):
                    logger.warning(f"[{self.name}] Type mismatch: key '{key}' should be string, got {type(value)}")
                    return False
                elif prop_type == "integer" and not isinstance(value, int):
                    logger.warning(f"[{self.name}] Type mismatch: key '{key}' should be integer, got {type(value)}")
                    return False
                elif prop_type == "number" and not isinstance(value, (int, float)):
                    logger.warning(f"[{self.name}] Type mismatch: key '{key}' should be number, got {type(value)}")
                    return False
                
                # Check enum constraints
                if "enum" in properties[key]:
                    allowed = properties[key]["enum"]
                    if value not in allowed:
                        logger.warning(f"[{self.name}] Value constraint violation: '{key}' value '{value}' not in {allowed}")
                        return False

        return True

    async def start_listening(self, topics: List[str]):
        """
        Starts processing loops for the specified broker topics.
        """
        self.running = True
        for topic in topics:
            queue = await self.broker.subscribe(topic)
            self._queues[topic] = queue
            task = asyncio.create_task(self._listen_loop(topic, queue))
            self._tasks.append(task)
            logger.info(f"[{self.name}] Subscribed to and listening on topic '{topic}'")

    async def _listen_loop(self, topic: str, queue: asyncio.Queue):
        """
        Internal message polling loop for subscribed topics.
        """
        while self.running:
            try:
                message = await queue.get()
                if message is None:  # Shutdown signal
                    queue.task_done()
                    break
                
                await self.process_message(topic, message)
                queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"[{self.name}] Error in processing loop for '{topic}': {e}", exc_info=True)

    @abstractmethod
    async def process_message(self, topic: str, message: Dict[str, Any]):
        """
        Abstract method to be implemented by child agents.
        """
        pass

    async def publish_finding(self, entity_id: str, entity_type: str, anomaly_type: str, severity: str, confidence: float, evidence: Dict[str, Any]):
        """
        Common helper to structure and publish anomaly findings to the message broker.
        """
        finding = {
            "agent_name": self.name,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "anomaly_type": anomaly_type,
            "severity": severity,
            "confidence": confidence,
            "evidence": evidence,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        if self.validate_message("anomaly_finding", finding):
            logger.info(f"[{self.name}] [VIOLATION DETECTED] Entity: {entity_id} ({entity_type}), Type: {anomaly_type}, Severity: {severity}, Confidence: {confidence:.2f}")
            await self.broker.publish("agent_findings", finding)
        else:
            logger.error(f"[{self.name}] Generated finding failed schema validation: {finding}")

    async def stop(self):
        """
        Gracefully shut down the agent.
        """
        self.running = False
        # Feed None to unblock queues
        for topic, queue in self._queues.items():
            try:
                queue.put_nowait(None)
            except Exception:
                pass
            await self.broker.unsubscribe(topic, queue)

        # Cancel all listening tasks
        for task in self._tasks:
            if not task.done():
                task.cancel()
        
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
            self._tasks.clear()
        
        logger.info(f"[{self.name}] Stopped successfully.")
