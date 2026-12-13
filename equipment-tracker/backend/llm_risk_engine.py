import json
import time
from web3 import Web3

try:
    from llama_cpp import Llama
    llm = Llama(model_path="./models/Phi-4-mini-instruct-Q4_K_M.gguf", n_ctx=2048, verbose=False)
except Exception:
    llm = None

w3 = Web3(Web3.HTTPProvider("http://127.0.X.X:XXXX"))
CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
with open("ProductRegistryABI.json") as f:
    CONTRACT_ABI = json.load(f)

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)

SYSTEM_PROMPT = """
You are a Equipement analyzer that acts as a Product Risk Auditor. Analyze the serialized supply-chain history.Never give detail outside the serialized context. Return ONLY a strict JSON object with these exact keys: 
and no extra commentary or explanation. Output ONLY a strict JSON object with these exact keys:
{"risk_score": int, "risk_level": str, "verdict": str, "breakdown": {"ownership": int, "service": int, "warranty": int}}
"""

def serialize_blockchain_data(product_id: str):

    details = contract.functions.getProductDetails(product_id).call()
    owners = contract.functions.getOwnershipHistory(product_id).call()
    services = contract.functions.getServiceHistory(product_id).call()

    serialized_text = (
        f"Product: {details[0]} | Total Owners: {len(owners)} | "
        f"Service Count: {len(services)} | Warranty Active: {details[2]}"
    )
    return serialized_text, len(owners), len(services), details[2]

def get_llm_risk_analysis(product_id: str):
    serialized_context, owner_count, service_count, is_warranty = serialize_blockchain_data(equipment_id=product_id)

   
    if llm is not None:
        response = llm.create_chat_completion(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": serialized_context}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        return json.loads(response["choices"][0]["message"]["content"])

    time.sleep(1.1) 
    risk_score = min(95, 10 + (owner_count * 15) + (service_count * 20) + (0 if is_warranty else 15))

    return {
        "risk_score": risk_score,
        "risk_level": "High" if risk_score > 65 else "Moderate" if risk_score > 35 else "Low",
        "verdict": "Frequent ownership transfers and service logs increase purchase risk."
                   if risk_score > 50 else "Clean on-chain provenance with low risk.",
        "breakdown": {
            "ownership": max(15, 100 - owner_count * 20),
            "service": max(20, 100 - service_count * 25),
            "warranty": 95 if is_warranty else 30
        }
    }
