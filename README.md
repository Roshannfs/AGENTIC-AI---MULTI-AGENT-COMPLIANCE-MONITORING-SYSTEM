# Meridian Global Bank - Multi-Agent Compliance Monitoring System

An event-driven, multi-agent AI architecture designed to monitor financial transactions and employee communications, perform real-time regulatory mapping, run Bayesian consensus evaluations, and enforce tamper-evident cryptographic WORM (Write Once Read Many) auditing.

This repository implements a compliance monitoring solution that scans trading data and communication streams to flag violations (e.g., spoofing, layering, off-channel communication, and sanctions evasion), combines findings using weighted domain authority rules, manages human-in-the-loop SLA routing, and secures compliance trails.

---

## Table of Contents
1. [Installation & Setup](#1-installation--setup)
2. [System Architecture](#2-system-architecture)
3. [Folder Structure](#3-folder-structure)
4. [Component & Tool Descriptions](#4-component--tool-descriptions)
5. [Memory Design & State Management](#5-memory-design--state-management)
6. [Workflow Diagrams](#6-workflow-diagrams)
7. [Example Outputs & Reports](#7-example-outputs--reports)

---

## 1. Installation & Setup

### Prerequisites
- **Python**: Version `3.10` or higher.
- **Operating System**: Windows (tested on Windows 10/11), macOS, or Linux.
- **Terminal Encoding (Windows)**: Set `PYTHONUTF8=1` in your environment to properly render Unicode status symbols and emojis in the CLI interface.

### Setup Guide
1. **Navigate to the Project Directory:**
   ```bash
   cd "c:\Projects\AGENTIC AI - MULTI-AGENT COMPLIANCE\AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM"
   ```

2. **Initialize a Python Virtual Environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment:**
   - **PowerShell (Windows):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Command Prompt (Windows):**
     ```cmd
     .\venv\Scripts\activate.bat
     ```
   - **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install Required Package Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Executing the CLI Demonstration
Start the interactive test platform by setting the UTF-8 flag and running the orchestrator:
- **PowerShell (Windows):**
  ```powershell
  $env:PYTHONUTF8=1
  python main_orchestrator.py
  ```
- **Bash (macOS/Linux):**
  ```bash
  PYTHONUTF8=1 python main_orchestrator.py
  ```

### Running the Test Suite
The unit tests verify inter-agent broker message delivery, Bayesian consensus mathematics, SLA tracking, and hash-chained integrity checking.
- **PowerShell (Windows):**
  ```powershell
  $env:PYTHONPATH="."
  .\venv\Scripts\pytest
  ```
- **Bash (macOS/Linux):**
  ```bash
  PYTHONPATH=. pytest
  ```

---

## 2. System Architecture

The Meridian global compliance monitor operates via a tiered, decoupled architecture where agents communicate asynchronously through a centralized Pub/Sub broker:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       1. Telemetry / Data Streams                       │
│             [Trade Executions / Fills]      [Employee Chats / Emails]   │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ (Ingestion)
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       2. Detection Agents Layer                         │
│   ┌───────────────────────────────┐     ┌───────────────────────────┐   │
│   │ Transaction Monitor (TM-001)  │     │ Comms NLP Scanner (CS-001)│   │
│   └───────────────┬───────────────┘     └─────────────┬─────────────┘   │
└───────────────────┼───────────────────────────────────┼─────────────────┘
                    │ (Publish Alert JSON)              │ (Publish Alert JSON)
                    ▼                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       3. Compliance Message Broker                      │
│                Topic: "compliance_alerts" (Schema Enforced)             │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ (Asynchronous Pub/Sub delivery)
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                 4. Enrichment, Consensus & Escalation                   │
│   ┌───────────────────────────────┐     ┌───────────────────────────┐   │
│   │     Consensus Engine          │◄───►│  Regulatory Tracker (RU)  │   │
│   │  (Bayesian Weight Resolver)   │     │  (Statute Code Enricher)  │   │
│   └───────────────┬───────────────┘     └───────────────────────────┘   │
└───────────────────┼─────────────────────────────────────────────────────┘
                    │ (Verdict Score >= 0.75 Escalation)
                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   5. Governance & Immutable Storage                     │
│  ┌───────────────────────────────┐   ┌───────────────────────────────┐   │
│  │   Human Escalation Tracker    │   │      Report Generator         │   │
│  │    (SLA Violation Engine)     │   │   (Evidence Markdown Output)  │   │
│  └───────────────────────────────┘   └───────────────┬───────────────┘   │
│                                                      │                   │
│  ┌───────────────────────────────┐                   │                   │
│  │   Cryptographic Logger (WORM) │◄──────────────────┘                   │
│  │  (SHA-256 Ledger Blockchain)  │                                       │
│  └───────────────────────────────┘                                       │
└─────────────────────────────────────────────────────────────────────────┘
```

### Architectural Tiers:
- **Telemetry & Simulation Layer:** Real-time data streams generated by trade patterns and chat sessions.
- **Agent Intelligence Layer (Detection & Enrichment):** 
  - `TransactionMonitor` performs microsecond placement-to-cancel timestamp delta analysis to identify spoofing and layering.
  - `CommunicationScanner` performs regex and simulated LLM analysis to identify regulatory circumvention intents (e.g. moving conversations to off-channel WhatsApp lines).
  - `RegulatoryTracker` intercepts findings and enriches them by attaching governing code records (FINRA, SEC, MiFID) and scaling confidence scores.
- **Consensus & Evaluation Layer:** The `ConsensusEngine` acts as an automated judge. When multiple signals are received for a single trade event, it applies domain authority weights (e.g., weighing `TransactionMonitor` higher on price actions, and `CommunicationScanner` higher on communicative intent) to resolve the conflict.
- **Governance & Storage Layer:**
  - `HumanEscalation` enforces SLA response timers across channels (Pager, SMS, Email).
  - `ReportGenerator` builds compliance dossiers in `reports/` summarizing the gathered evidence.
  - `CryptographicAuditLogger` secures the ledger to satisfy **SEC Rule 17a-4(f)** via hash chaining, where each entry contains a cryptographic seal linked to the hash of the preceding block.

---

## 3. Folder Structure

```
AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/
├── agents/                       # AI Compliance Agents
│   ├── __init__.py               # Packages exposure
│   ├── base_agent.py             # Abstract BaseAgent handling schema loading & validation
│   ├── comms_scanner.py          # CS agent checking chats for evasion & collusion
│   ├── regulatory_tracker.py     # RU agent tracking and mapping FINRA/SEC statute codes
│   ├── report_generator.py       # RG agent generating MD reports for escalations
│   └── transaction_monitor.py    # TM agent detecting market spoofing and cancels <500ms
├── config/                       # Configuration schemas & static rule parameters
│   ├── agent_schemas.json        # Strict JSON Schema definition files (WORM compliant)
│   └── regulatory_rules.json     # SLA rules, prohibited lexicon lists, and thresholds
├── core/                         # Central compliance architecture components
│   ├── __init__.py               # Core exports
│   ├── audit_logger.py           # Immutable ledger appending chained SHA-256 blocks
│   ├── consensus_engine.py       # Bayesian authority score resolver & escalater
│   ├── human_escalation.py       # Escalation ticket generator and SLA monitor
│   └── message_broker.py         # Thread-safe pub/sub broker with strict schema checks & DLQ
├── data_sim/                     # Synthetic trace simulators
│   ├── __init__.py               # Simulators package
│   ├── comms_simulator.py        # Generates fake emails and chats containing breaches
│   └── trade_simulator.py        # Generates spoofing executions (PLACE -> CANCEL -> FILL)
├── reports/                      # Auto-generated markdown compliance audit reports
├── tests/                        # Pytest unit tests
│   └── test_compliance_system.py # Validates broker, consensus, audit logging, & SLAs
├── main_orchestrator.py          # Interactive testing CLI & automated simulation script
├── requirements.txt              # Python library dependencies
└── meridian_audit_trail.jsonl    # Log files holding the hash-chained audit trails
```

---

## 4. Component & Tool Descriptions

| Component / File | Location | Primary Responsibility |
| :--- | :--- | :--- |
| **ComplianceMessageBroker** | [message_broker.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/core/message_broker.py) | Coordinates thread-safe inter-agent pub/sub messaging. Includes schema checking and routes malformed payloads to a Dead Letter Queue (DLQ). |
| **ConsensusEngine** | [consensus_engine.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/core/consensus_engine.py) | Implements Bayesian weighted combination of alerts. Escalates incidents exceeding the `0.75` confidence threshold. |
| **CryptographicAuditLogger** | [audit_logger.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/core/audit_logger.py) | Chains SHA-256 cryptographic hashes of audit payloads to detect any retro-active alterations in the `.jsonl` ledger. |
| **HumanEscalation** | [human_escalation.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/core/human_escalation.py) | Manages compliance officer notifications (Pager/SMS/Email), defines response deadlines, and monitors SLA breaches. |
| **TransactionMonitor** | [transaction_monitor.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/agents/transaction_monitor.py) | Scans a pandas trade database to detect order patterns cancelled in `<500ms` prior to execution on the opposite book side. |
| **CommunicationScanner** | [comms_scanner.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/agents/comms_scanner.py) | Regex scans messages for keywords (e.g. "WhatsApp", "offline") and runs simulated LLM intent processing. |
| **RegulatoryTracker** | [regulatory_tracker.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/agents/regulatory_tracker.py) | Maps incoming violations to standard codes (e.g. SEC Rule 10b-5) and enriches alerts with fine exposures. |
| **ReportGenerator** | [report_generator.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/agents/report_generator.py) | Automates markdown file reporting for flagged incidents, formatting detailed context and cryptographic seals. |
| **Main Orchestrator** | [main_orchestrator.py](file:///c:/Projects/AGENTIC%20AI%20-%20MULTI-AGENT%20COMPLIANCE/AGENTIC-AI---MULTI-AGENT-COMPLIANCE-MONITORING-SYSTEM/main_orchestrator.py) | Boots components, registers topic callbacks, handles terminal inputs, and launches simulated test scenarios. |

---

## 5. Memory Design & State Management

The compliance system maintains a stateless inter-agent design, delegating persistence and state validation to distinct nodes:

```
                           ┌──────────────────────────┐
                           │   JSON validation files  │
                           │  (config/agent_schemas)  │
                           └────────────┬─────────────┘
                                        │
                                        ▼
┌────────────────────────┐ ┌──────────────────────────┐ ┌────────────────────────┐
│  Transient Broker State│ │   Consensus Engine Memory│ │ Escalation SLA Records │
│  (Topics, Queues, DLQ) │ │(active_conflicts trade ID)│ │ (active_escalations)   │
└────────────────────────┘ └──────────────────────────┘ └────────────────────────┘
                                        │
                                        ▼
                           ┌──────────────────────────┐
                           │   Cryptographic Hash     │
                           │(logger.previous_hash state)│
                           └────────────┬─────────────┘
                                        │
                                        ▼
                           ┌──────────────────────────┐
                           │   WORM ledger on disk    │
                           │  (meridian_audit_trail)  │
                           └──────────────────────────┘
```

1. **Transient State (Decoupled Bus):** Inter-agent telemetry is transient. Messages are serialized as structured JSONs and placed on specific broker topics. There is no shared global variable state between agents, enabling modular deployment.
2. **In-Memory Conflict Resolution Space:** The `ConsensusEngine` manages a temporary memory table (`self.active_conflicts = defaultdict(list)`) indexed by `trade_id`. This groups separate warnings coming from TM, CS, and RU. When the criteria of minimum alerts are met, it resolves consensus and purges or flags the memory.
3. **Escalation SLA State:** `HumanEscalation` maintains a state map (`self.active_escalations = {}`) tracking deadlines and statuses (`PENDING`, `RESOLVED`, `BREACHED`). Timers run relative to UTC, enforcing SLA metrics.
4. **Agent Schemas Configuration:** Standard structures are validated against schemas dynamically parsed from `config/agent_schemas.json`. Agents query local configurations to execute safety checks on outgoing payloads.
5. **Cryptographic State Chaining:** The `CryptographicAuditLogger` holds the running SHA-256 chain value in `self.previous_hash` (initializes as a genesis hash string of `0`s). For every new entry written to `meridian_audit_trail.jsonl`, it calculates a new signature hash combining the entry payload with the active `previous_hash`, ensuring immutable, tamper-evident chaining.
   > [!NOTE]
   > On system startup, the running ledger starts from the genesis hash. When appending logs, the verifier validates the chain relative to consecutive runs. If historical ledger lines are preserved on disk, re-running the system appends new sequences starting from the genesis hash again.

---

## 6. Workflow Diagrams

### 1. High-Level Telemetry-to-Escalation Flow
```mermaid
graph TD
    A[Telemetry / Data Streams] -->|Trades| B(Transaction Monitor TM)
    A -->|Chats / Emails| C(Communication Scanner CS)
    B -->|Publish Alert| D[Message Broker]
    C -->|Publish Alert| D
    D -->|Compliance Alerts| E(Consensus Engine)
    E -->|Fetch Rules / Enriched| F(Regulatory Tracker RU)
    F -->|Enriched Finding| D
    E -->|Consensus Evaluated| G{Verdict Score >= 0.75?}
    G -->|Yes| H[Escalate to Human Queue]
    G -->|No| I[Suppress & Log False Positive]
    H -->|SLA Ticket| J(Human Escalation Tracking)
    H -->|Compile Reports| K(Report Generator RG)
    K -->|Write Report file| L[reports/compliance_report_*.md]
    H -->|Log Audit Trail| M(Cryptographic Audit Logger)
    M -->|Immutable Hash Chaining| N[(WORM Log File)]
```

### 2. Bayesian Consensus Evaluation Sequence
```mermaid
sequenceDiagram
    autonumber
    actor CLI as Orchestrator / Simulators
    participant MB as Compliance Message Broker
    participant CE as Consensus Engine
    participant RU as Regulatory Tracker
    participant RG as Report Generator (Mock)
    participant AL as Cryptographic Audit Logger

    CLI->>MB: Publish TM Alert (Spoofing, Confidence: 88%)
    MB->>CE: Route Alert
    Note over CE: Single alert received (TRD-CS20-9942).<br/>Wait for consensus.

    CLI->>MB: Publish CS Alert (Collusion, Confidence: 95%)
    MB->>CE: Route Alert
    Note over CE: Second alert received.<br/>Evaluate consensus.<br/>Weighted Score: 89.1% (>= 75%)
    CE->>MB: Publish Escalation Event
    MB->>RG: Route Escalation
    RG->>MB: Publish to audit_trail
    MB->>AL: Route to Secure Log
    Note over AL: SHA-256 chain updated.<br/>Write to WORM log.

    CLI->>MB: Publish RU Alert (EDD Sanction, Confidence: 99%)
    MB->>CE: Route Alert
    Note over CE: Third alert received.<br/>Evaluate consensus.<br/>Weighted Score: 92.1% (>= 75%)
    CE->>MB: Publish Escalation Event
    MB->>RG: Route Escalation
    RG->>MB: Publish to audit_trail
    MB->>AL: Route to Secure Log
    Note over AL: SHA-256 chain updated.<br/>Write to WORM log.
```

---

## 7. Example Outputs & Reports

### Automated Test Trace
Executing option `3` in the interactive testing console simulates a CS-20 Trade-Based Money Laundering stream:

```
[SYSTEM] Booting Meridian Global Bank Multi-Agent Architecture...
[BROKER] Audit Logger successfully subscribed to 'audit_trail'
[BROKER] Consensus Engine successfully subscribed to 'compliance_alerts'
[BROKER] Report Generator (RG) successfully subscribed to 'escalation_queue'

==================================================
 🛠️ ENTERING INTERACTIVE TESTING MODE
==================================================

What would you like to do?
1. Inject a Manual Trade (Test TM Spoofing Thresholds)
2. Inject an Employee Chat (Test CS Intent Parsing)
3. Run the Automated CS-20 Money Laundering Test
4. Exit System & Verify Audit Logs

Select (1/2/3/4): 3
[SYSTEM] Injecting CS-20 Trade-Based Money Laundering Stream...

[CONSENSUS ENGINE] Conflict detected on Trade TRD-CS20-9942. Resolving...

[REPORT GENERATOR] 🚨 MULTI-AGENT ESCALATION RECEIVED!
--> Compiling SAR for Trade ID: TRD-CS20-9942
--> Formatting Board-Level Risk Report for CCO...
[AUDIT LOGGER] 🔒 Record secured immutably. Chain Hash: 29890f3306cd...

[CONSENSUS ENGINE] Conflict detected on Trade TRD-CS20-9942. Resolving...

[REPORT GENERATOR] 🚨 MULTI-AGENT ESCALATION RECEIVED!
--> Compiling SAR for Trade ID: TRD-CS20-9942
--> Formatting Board-Level Risk Report for CCO...
[AUDIT LOGGER] 🔒 Record secured immutably. Chain Hash: 484df31fa1e5...
```

### Compliance Report Output Dossier
When the `ReportGenerator` agent receives an escalation, it automatically creates a markdown file in the `reports/` folder:

```markdown
# COMPLIANCE INVESTIGATION REPORT: TRANSACTION TRD-CS20-9942
**Report Generated:** 2026-07-08 11:43:28 UTC
**Consensus Verdict:** `ESCALATE`
**Aggregate Risk Score:** 92.1%

## Executive Summary
> [!WARNING]
> Immediate human compliance officer review is required. Multiple anomalous events detected. Aggregate risk score exceeds limits.

## Audit Trail & Evidence
The consensus engine compiled 3 triggering event(s):

### Finding 1: Price Anomaly / Routing Anomaly (by TM-001)
- **Timestamp:** 2026-07-08T11:41:02.128Z
- **Severity:** `HIGH`
- **Confidence:** 88.0%
- **Evidence Context:**
```json
{
  "trade_id": "TRD-CS20-9942",
  "anomaly": "Letters of credit 300% above market value. 5 intermediary banks."
}
```

### Finding 2: Compliance Override / Collusion (by CS-001)
- **Timestamp:** 2026-07-08T11:41:02.630Z
- **Severity:** `CRITICAL`
- **Confidence:** 95.0%
- **Evidence Context:**
```json
{
  "trade_id": "TRD-CS20-9942",
  "chat_log": "RM overrode compliance screening flags twice."
}
```

### Finding 3: Sanctions / EDD Violation (by RU-001)
- **Timestamp:** 2026-07-08T11:41:03.132Z
- **Severity:** `CRITICAL`
- **Confidence:** 99.0%
- **Evidence Context:**
```json
{
  "trade_id": "TRD-CS20-9942",
  "rule": "Beneficiary country added to EDD list 2 weeks ago."
}
```

## Forensic Crypto-Seal Verification
This document was compiled and verified by the WORM cryptographic logging system. All matching logs are chained. Modification of this telemetry will break the cryptographic integrity of the core audit trail.
```
