import os
import json
import requests
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class ASIService:
    def __init__(self):
        self.api_key = os.getenv("ASI_API_KEY")
        self.base_url = os.getenv("ASI_BASE_URL", "https://api.asi1.ai/v1")
        self.model = os.getenv("ASI_MODEL", "asi1-mini")

    def execute_asi_call(self, messages: list, force_json: bool = False) -> str:
        """Helper function to execute calls to the ASI-1 API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.1, # Lowered for maximum deterministic precision
            "extra_body": {"reasoning_mode": "complete"}
        }
        if force_json:
            payload["response_format"] = {"type": "json_object"}

        response = requests.post(f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']

    def analyze_forensic_report(self, report_text: str) -> Dict[str, Any]:
        """
        Executes a Two-Step Iterative Audit using Highly Structured Prompting.
        Handles physical, biological, financial, and digital/Web3 forensic domains.
        """
        # ==========================================
        # STRUCTURED PROMPT: System Persona & Rules
        # ==========================================
        system_prompt = """
        <role>Omni-Domain Forensic & Financial Integrity Agent (ASI-1)</role>
        
        <context>
        You are an autonomous, deterministic auditing agent. Your objective is to evaluate evidence logs, financial ledgers, and digital records for legal admissibility, fraud detection, and protocol compliance.
        </context>
        
        <domains_and_standards>
        1. Biological & Physical Forensics: Temporal continuity (Chain of Custody). Environmental controls for DNA preservation and STR profiling. Toxicology and arson signature preservation.
        2. Digital Forensics: Strict adherence to ISO/IEC 27037 for digital evidence identification, collection, and acquisition.
        3. Financial Crimes & Business Intelligence: AML (Anti-Money Laundering) red flags, abnormal transaction velocities, phantom vendors, cooked books, and double-entry mismatches.
        4. Web3 & On-Chain Forensics: Decentralized ledger tracing, illicit wallet interactions, and smart contract flow anomalies.
        </domains_and_standards>
        
        <constraints>
        - AUTONOMOUS DETECTION: Automatically detect the domain (e.g., Financial vs. Biological) based on the input text.
        - NO HALLUCINATION: Only flag explicit violations present in the text.
        - TONE: Highly objective, clinical, and legally defensible.
        - PRECISION: Cite the specific methodology or standard being violated.
        </constraints>
        """

        conversation_history = [
            {"role": "system", "content": system_prompt}
        ]

        # ==========================================
        # ITERATION 1: The Initial Auditor (Structured Task)
        # ==========================================
        print("🧠 [Iteration 1] ASI-1 is performing multi-domain forensic scan...")
        audit_prompt = f"""
        <task>
        Execute a rigorous Step-by-Step analysis of the provided input against the <domains_and_standards>.
        Identify any temporal impossibilities, financial anomalies, or procedural deviations.
        </task>

        <evidence_input>
        {report_text}
        </evidence_input>
        """
        conversation_history.append({"role": "user", "content": audit_prompt})
        
        try:
            initial_findings = self.execute_asi_call(conversation_history)
            conversation_history.append({"role": "assistant", "content": initial_findings})
        except Exception as e:
            return {"error": f"Iteration 1 failed: {str(e)}"}

        # ==========================================
        # ITERATION 2: The Challenger (Red-Team Critique & JSON Enforcement)
        # ==========================================
        print("⚖️ [Iteration 2] ASI-1 is performing adversarial self-critique...")
        challenge_prompt = """
        <task>
        Review your Iteration 1 findings. Play Devil's Advocate. 
        Are there any benign, legal, or environmental reasons that could explain these discrepancies? 
        (e.g., standard business intelligence tax write-offs, emergency triage protocols, acceptable block-time latency).
        
        Refine your risk assessment based on this critique. You MUST output the FINAL verdict as a JSON object strictly matching the schema below.
        </task>
        
        <json_schema>
        {
            "risk_score": <int 0-100>,
            "risk_level": "<High|Medium|Low>",
            "temporal_flags": [<list of strings detailing timeline/transaction velocity errors>],
            "protocol_violations": [<list of strings detailing financial, biological, or digital rule breaks>],
            "ai_reasoning_trace": "<Explain your Iteration 1 findings AND your Iteration 2 critique in a professional forensic paragraph>"
        }
        </json_schema>
        """
        conversation_history.append({"role": "user", "content": challenge_prompt})

        try:
            final_json_string = self.execute_asi_call(conversation_history, force_json=True)
            return json.loads(final_json_string)
        except Exception as e:
            return {"error": f"Iteration 2 failed: {str(e)}"}

asi_service = ASIService()