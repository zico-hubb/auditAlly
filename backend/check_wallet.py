import os
from dotenv import load_dotenv
from cosmpy.aerial.client import LedgerClient, NetworkConfig
from cosmpy.aerial.wallet import LocalWallet
from cosmpy.crypto.keypairs import PrivateKey

load_dotenv()

def check_asi_balance():
    priv_key_hex = os.getenv("ASI_PRIVATE_KEY")
    
    cfg = NetworkConfig(
        chain_id="asichain_12345-1", 
        url="grpc+https://grpc.dev.asichain.io:443",
        fee_minimum_gas_price=1,
        fee_denomination="atestfet",
        staking_denomination="atestfet",
    )
    client = LedgerClient(cfg)
    
    try:
        # Load from Private Key
        priv_key = PrivateKey(bytes.fromhex(priv_key_hex))
        wallet = LocalWallet(priv_key)
        
        balance = client.query_bank_balance(wallet.address())
        print(f"✅ Wallet Address: {wallet.address()}")
        print(f"💰 Current Balance: {balance} atestfet")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_asi_balance()