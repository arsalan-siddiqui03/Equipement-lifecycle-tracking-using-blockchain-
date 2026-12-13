from datetime import datetime
from web3 import Web3
from backend.config import GANACHE_URL, CONTRACT_ADDRESS, CONTRACT_ABI

w3 = Web3(Web3.HTTPProvider(GANACHE_URL))


def get_contract():
    if not w3.is_connected():
        raise ConnectionError("Ganache blockchain is not connected at " + GANACHE_URL)
    checksum_addr = Web3.to_checksum_address(CONTRACT_ADDRESS)
    return w3.eth.contract(address=checksum_addr, abi=CONTRACT_ABI)


def _send_tx(tx_func):
    default_account = w3.eth.accounts[0]
    tx_hash = tx_func.transact({"from": default_account, "gas": 3000000})
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return receipt.transactionHash.hex()


def now_str():
    return datetime.now().strftime("%d %b %Y, %I:%M %p")


def _compute_alerts(warranty_void, mfg_date_str, warranty_years, next_maint_str, history):
    """Simple if-else check for Warranty Status and Maintenance Alert Banner."""
    today = datetime.now().date()

    warranty_expired = False
    try:
        mfg_dt = datetime.strptime(mfg_date_str, "%Y-%m-%d").date()
        expiry_dt = mfg_dt.replace(year=mfg_dt.year + int(warranty_years))
        if today > expiry_dt:
            warranty_expired = True
    except Exception:
        pass

    # Check if any unverified repair exists in history
    has_unverified = warranty_void or any(
        h["eventType"] == "SERVICE_UNVERIFIED" for h in history
    )

    if has_unverified:
        return {
            "warrantyStatus": "VOID",
            "alertLevel": "danger",
            "alertMessage": "Warranty Void due to unverified repairing"
        }

    if warranty_expired:
        return {
            "warrantyStatus": "EXPIRED",
            "alertLevel": "warning",
            "alertMessage": f"Warranty Expired | Next Maintenance on {next_maint_str}"
        }

    overdue = False
    try:
        next_dt = datetime.strptime(next_maint_str, "%Y-%m-%d").date()
        if today > next_dt:
            overdue = True
    except Exception:
        pass

    if overdue:
        return {
            "warrantyStatus": "VALID",
            "alertLevel": "warning",
            "alertMessage": "Maintenance Overdue - Do Maintenance"
        }

    return {
        "warrantyStatus": "VALID",
        "alertLevel": "success",
        "alertMessage": f"Next Maintenance on {next_maint_str}"
    }


def create_equipment(name, serial_no, mfg_date, provider_name, warranty_years, next_maint, on_sale):
    contract = get_contract()
    tx_hash = _send_tx(
        contract.functions.createEquipment(
            name,
            serial_no,
            mfg_date,
            provider_name,
            int(warranty_years),
            next_maint,
            bool(on_sale),
            now_str()
        )
    )
    equip_id = contract.functions.equipmentCount().call()
    return {"equipId": equip_id, "txHash": tx_hash}


def toggle_sale(equip_id):
    contract = get_contract()
    tx_hash = _send_tx(contract.functions.toggleSale(int(equip_id)))
    return {"txHash": tx_hash}


def get_equipment_details(equip_id):
    contract = get_contract()
    eq = contract.functions.equipments(int(equip_id)).call()
    if not eq[10]:  # exists == False
        return None

    hist_count = contract.functions.getHistoryCount(int(equip_id)).call()
    history = []
    for i in range(hist_count):
        item = contract.functions.getHistoryItem(int(equip_id), i).call()
        history.append({
            "eventType": item[0],
            "actorName": item[1],
            "details": item[2],
            "timestamp": item[3]
        })

        alerts = _compute_alerts(eq[9], eq[3], eq[5], eq[6], history)
    analytics = _compute_analytics(alerts["warrantyStatus"], eq[3], eq[5], eq[6], history)

    return {
        "id": eq[0],
        "name": eq[1],
        "serialNo": eq[2],
        "mfgDate": eq[3],
        "providerName": eq[4],
        "warrantyYears": eq[5],
        "nextMaintenanceDate": eq[6],
        "currentOwner": eq[7],
        "onSale": eq[8],
        "warrantyVoid": eq[9],
        "warrantyStatus": alerts["warrantyStatus"],
        "alertLevel": alerts["alertLevel"],
        "alertMessage": alerts["alertMessage"],
        "analytics": analytics,
        "history": history
    }


def get_all_equipments():
    contract = get_contract()
    total = contract.functions.equipmentCount().call()
    items = []
    for i in range(1, total + 1):
        data = get_equipment_details(i)
        if data:
            items.append(data)
    return items


def create_request(equip_id, req_type, requester, target_owner):
    contract = get_contract()
    tx_hash = _send_tx(
        contract.functions.createRequest(
            int(equip_id),
            req_type,
            requester,
            target_owner
        )
    )
    req_id = contract.functions.requestCount().call()
    return {"reqId": req_id, "txHash": tx_hash}


def respond_request(req_id, accept):
    contract = get_contract()
    tx_hash = _send_tx(
        contract.functions.respondRequest(int(req_id), bool(accept), now_str())
    )
    return {"txHash": tx_hash}


def add_unverified_log(req_id, equip_id, repairman, work_details):
    contract = get_contract()
    tx_hash = _send_tx(
        contract.functions.addUnverifiedLog(
            int(req_id),
            int(equip_id),
            repairman,
            work_details,
            now_str()
        )
    )
    return {"txHash": tx_hash}


def get_all_requests():
    contract = get_contract()
    total = contract.functions.requestCount().call()
    reqs = []
    for i in range(1, total + 1):
        r = contract.functions.requests(i).call()
        eq = get_equipment_details(r[1])
        reqs.append({
            "reqId": r[0],
            "equipId": r[1],
            "reqType": r[2],
            "requester": r[3],
            "targetOwner": r[4],
            "status": r[5],
            "equipName": eq["name"] if eq else "Unknown",
            "serialNo": eq["serialNo"] if eq else "-",
            "providerName": eq["providerName"] if eq else "-",
            "warrantyStatus": eq["warrantyStatus"] if eq else "-"
        })
    return reqs


def _compute_analytics(warranty_status, mfg_date_str, warranty_years, next_maint_str, history):
    """Deterministic rule engine for Health Speedometer, Buy Verdict, Breakdown Risk & Depreciation Curve."""
    today = datetime.now().date()

    verified_count = sum(1 for h in history if h["eventType"] == "SERVICE_VERIFIED")
    unverified_count = sum(1 for h in history if h["eventType"] == "SERVICE_UNVERIFIED")
    transfer_count = sum(1 for h in history if h["eventType"] == "TRANSFER")
    total_repairs = verified_count + unverified_count

    days_to_maint = 999
    try:
        next_dt = datetime.strptime(next_maint_str, "%Y-%m-%d").date()
        days_to_maint = (next_dt - today).days
    except Exception:
        pass

    health = 95
    if verified_count >= 1:
        health = 92
    if total_repairs >= 3:
        health = 75
    if 0 <= days_to_maint <= 15:
        health = min(health, 70)
    elif days_to_maint < 0:
        health = min(health, 50)
    if unverified_count > 0 or warranty_status == "VOID":
        health = max(32, health - 30)
    if warranty_status == "EXPIRED":
        health = max(40, health - 10)

    risk = 12
    if 0 <= days_to_maint <= 15:
        risk += 22
    elif days_to_maint < 0:
        risk += 42
    if total_repairs >= 3:
        risk += 20
    if unverified_count > 0 or warranty_status == "VOID":
        risk += 35
    risk = min(96, max(8, risk))

    if warranty_status == "VOID" or health < 55:
        verdict = "HIGH RISK / AVOID"
        verdict_level = "danger"
        if warranty_status == "VOID":
            verdict_reason = "Warranty voided due to unverified repair; high risk of hidden component failure."
        else:
            verdict_reason = "Overdue maintenance has degraded core machine reliability."
    elif transfer_count >= 2 or total_repairs >= 3 or (0 <= days_to_maint <= 15) or warranty_status == "EXPIRED":
        verdict = "BUY WITH CAUTION"
        verdict_level = "warning"
        if transfer_count >= 2 and total_repairs >= 3:
            verdict_reason = "Multiple ownership transfers & frequent servicing detected; inspect wear parts first."
        elif transfer_count >= 2:
            verdict_reason = f"Machine changed hands {transfer_count} times; verify physical condition before purchase."
        elif total_repairs >= 3:
            verdict_reason = f"High service frequency ({total_repairs} repairs logged); check for recurring wear."
        elif warranty_status == "EXPIRED":
            verdict_reason = "OEM warranty period has expired; future repair costs are out-of-pocket."
        else:
            verdict_reason = f"Scheduled maintenance due in {days_to_maint} days; factor upcoming AMC cost."
    else:
        verdict = "STRONG BUY"
        verdict_level = "success"
        if verified_count >= 1:
            verdict_reason = "Verified OEM maintenance history with active warranty and clean ownership."
        else:
            verdict_reason = "Near-new condition with active OEM warranty and zero unverified repairs."

    val = 100
    curve = [{"label": "Mfg", "value": val}]
    for idx, h in enumerate(history):
        ev = h["eventType"]
        if ev == "CREATED":
            continue
        elif ev == "TRANSFER":
            val = max(20, val - 8)
            curve.append({"label": f"Owner {idx}", "value": val})
        elif ev == "SERVICE_VERIFIED":
            val = max(20, val - 2)
            curve.append({"label": "OEM Svc", "value": val})
        elif ev == "SERVICE_UNVERIFIED":
            val = max(15, val - 25)
            curve.append({"label": "Local Fix", "value": val})

    if days_to_maint < 0 or warranty_status == "EXPIRED":
        val = max(15, val - 12)
    curve.append({"label": "Now", "value": val})

    return {
        "healthScore": health,
        "breakdownRisk": risk,
        "verdict": verdict,
        "verdictLevel": verdict_level,
        "verdictReason": verdict_reason,
        "depreciationCurve": curve
    }
