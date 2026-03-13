import os
import json
import time
from dotenv import load_dotenv
from cosmpy.aerial.client import LedgerClient, NetworkConfig
from cosmpy.aerial.wallet import LocalWallet
from cosmpy.crypto.keypairs import PrivateKey

load_dotenv()

class ChainService:
    def __init__(self):
        # Using the Hex Private Key from .env
        self.priv_key_hex = os.getenv("ASI_PRIVATE_KEY")
        
        # STABLE TESTNET CONFIG (Dorado / ASI DevNet)
        # Replaces the unreachable grpc.dev.asichain.io
        self.cfg = NetworkConfig(
            chain_id="dorado-1", 
            url="grpc+https://grpc-dorado.fetch.ai:443",
            fee_minimum_gas_price=5000000000,
            fee_denomination="atestfet",
            staking_denomination="atestfet",
        )
        self.client = LedgerClient(self.cfg)
        
        try:
            if not self.priv_key_hex:
                raise ValueError("ASI_PRIVATE_KEY is missing from .env")
                
            # Convert hex string to bytes and initialize the wallet
            priv_key = PrivateKey(bytes.fromhex(self.priv_key_hex))
            self.wallet = LocalWallet(priv_key)
            print(f"📡 Wallet Loaded: {self.wallet.address()}")
        except Exception as e:
            print(f"❌ Wallet Load Error: {e}")
            self.wallet = None

    def anchor_audit(self, file_hash: str, risk_score: int, logic_hash: str) -> dict:
        """
        Broadcasts forensic metadata to the Dorado Testnet as a transaction memo.
        """
        if not self.wallet:
            return {"error": "Wallet not initialized. Check ASI_PRIVATE_KEY in .env."}

        # Prepare compact forensic metadata for the on-chain Memo
        metadata = {
            "app": "AuditAlly",
            "ev_h": file_hash[:16],
            "lg_h": logic_hash[:16],
            "score": risk_score,
            "ts": int(time.time())
        }
        
        memo = json.dumps(metadata)

        try:
            print(f"🔗 [ASI Chain] Broadcasting metadata to Dorado Testnet...")
            
            # Sending a 0-value transaction to yourself to record the Memo
            tx = self.client.send_tokens(
                self.wallet.address(), 
                1, 
                "atestfet", 
                self.wallet, 
                memo=memo
            )
            
            # Wait for block confirmation
            tx.wait_to_complete()
            
            print(f"✅ [ASI Chain] Success. TxHash: {tx.tx_hash}")
            
            return {
                "tx_hash": tx.tx_hash,
                "network": "ASI (Dorado Testnet)",
                "explorer_url": f"https://explore-dorado.fetch.ai/transactions/{tx.tx_hash}",
                "payload_anchored": {
                    "ai_logic_hash": logic_hash,
                    "evidence_hash": file_hash,
                    "risk_score": risk_score,
                    "timestamp": metadata["ts"]
                }
            }
        except Exception as e:
            print(f"❌ Blockchain Error: {e}")
            return {"error": str(e), "status": "failed_broadcast"}

chain_service = ChainService()