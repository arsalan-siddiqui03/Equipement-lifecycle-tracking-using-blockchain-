import socket

GANACHE_URL = "http://127.0.0.1:7545"

CONTRACT_ADDRESS = "0x6d35D1aC45d9E8C8DDc011673eEa2d7575871706"

CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "_reqId", "type": "uint256"},
            {"internalType": "uint256", "name": "_equipId", "type": "uint256"},
            {"internalType": "string", "name": "_repairman", "type": "string"},
            {"internalType": "string", "name": "_workDetails", "type": "string"},
            {"internalType": "string", "name": "_timestamp", "type": "string"}
        ],
        "name": "addUnverifiedLog",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "string", "name": "_name", "type": "string"},
            {"internalType": "string", "name": "_serialNo", "type": "string"},
            {"internalType": "string", "name": "_mfgDate", "type": "string"},
            {"internalType": "string", "name": "_providerName", "type": "string"},
            {"internalType": "uint256", "name": "_warrantyYears", "type": "uint256"},
            {"internalType": "string", "name": "_nextMaintenanceDate", "type": "string"},
            {"internalType": "bool", "name": "_onSale", "type": "bool"},
            {"internalType": "string", "name": "_timestamp", "type": "string"}
        ],
        "name": "createEquipment",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "uint256", "name": "_equipId", "type": "uint256"},
            {"internalType": "string", "name": "_reqType", "type": "string"},
            {"internalType": "string", "name": "_requester", "type": "string"},
            {"internalType": "string", "name": "_targetOwner", "type": "string"}
        ],
        "name": "createRequest",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "uint256", "name": "_reqId", "type": "uint256"},
            {"internalType": "bool", "name": "_accept", "type": "bool"},
            {"internalType": "string", "name": "_timestamp", "type": "string"}
        ],
        "name": "respondRequest",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_equipId", "type": "uint256"}],
        "name": "toggleSale",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "equipmentCount",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "name": "equipments",
        "outputs": [
            {"internalType": "uint256", "name": "id", "type": "uint256"},
            {"internalType": "string", "name": "name", "type": "string"},
            {"internalType": "string", "name": "serialNo", "type": "string"},
            {"internalType": "string", "name": "mfgDate", "type": "string"},
            {"internalType": "string", "name": "providerName", "type": "string"},
            {"internalType": "uint256", "name": "warrantyYears", "type": "uint256"},
            {"internalType": "string", "name": "nextMaintenanceDate", "type": "string"},
            {"internalType": "string", "name": "currentOwner", "type": "string"},
            {"internalType": "bool", "name": "onSale", "type": "bool"},
            {"internalType": "bool", "name": "warrantyVoid", "type": "bool"},
            {"internalType": "bool", "name": "exists", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_equipId", "type": "uint256"}],
        "name": "getHistoryCount",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "uint256", "name": "_equipId", "type": "uint256"},
            {"internalType": "uint256", "name": "_index", "type": "uint256"}
        ],
        "name": "getHistoryItem",
        "outputs": [
            {"internalType": "string", "name": "eventType", "type": "string"},
            {"internalType": "string", "name": "actorName", "type": "string"},
            {"internalType": "string", "name": "details", "type": "string"},
            {"internalType": "string", "name": "timestamp", "type": "string"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "requestCount",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "name": "requests",
        "outputs": [
            {"internalType": "uint256", "name": "reqId", "type": "uint256"},
            {"internalType": "uint256", "name": "equipId", "type": "uint256"},
            {"internalType": "string", "name": "reqType", "type": "string"},
            {"internalType": "string", "name": "requester", "type": "string"},
            {"internalType": "string", "name": "targetOwner", "type": "string"},
            {"internalType": "string", "name": "status", "type": "string"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]


def get_local_ip():
    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127."):
                return ip
    except Exception:
        pass
    return "127.0.0.1"
