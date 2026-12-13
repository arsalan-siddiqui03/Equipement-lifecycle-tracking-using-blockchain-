from flask import Blueprint, render_template, request, jsonify, redirect, url_for ,send_file
from backend.config import get_local_ip
from backend import blockchain as bc
import io
import qrcode
main_bp = Blueprint("main", __name__)


def _base_url():
    ip = get_local_ip()
    return f"http://{ip}:5000"



@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dashboard")
def dashboard():
    user = request.args.get("user", "").lower()
    if user == "manufacturer":
        return render_template("manufacturer.html", user="manufacturer", base_url=_base_url())
    elif user in ("rahul", "amit"):
        return render_template("owner_dashboard.html", user=user, base_url=_base_url())
    elif user == "kunal":
        return redirect(url_for("main.product_page", equip_id=1, role="kunal"))
    return redirect(url_for("main.index"))


@main_bp.route("/product/<int:equip_id>")
def product_page(equip_id):
    role = request.args.get("role", "guest").lower()
    return render_template("product.html", equip_id=equip_id, initial_role=role, base_url=_base_url())



@main_bp.route("/api/equipments", methods=["GET"])
def api_get_equipments():
    try:
        items = bc.get_all_equipments()
        return jsonify({"success": True, "equipments": items, "baseUrl": _base_url()})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/equipment/<int:equip_id>", methods=["GET"])
def api_get_single_equipment(equip_id):
    try:
        item = bc.get_equipment_details(equip_id)
        if not item:
            return jsonify({"success": False, "error": "Equipment not found"}), 404
        return jsonify({"success": True, "equipment": item, "baseUrl": _base_url()})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/equipment/create", methods=["POST"])
def api_create_equipment():
    data = request.get_json()
    try:
        res = bc.create_equipment(
            name=data["name"],
            serial_no=data["serialNo"],
            mfg_date=data["mfgDate"],
            provider_name=data["providerName"],
            warranty_years=data["warrantyYears"],
            next_maint=data["nextMaintenanceDate"],
            on_sale=data.get("onSale", True)
        )
        qr_url = f"{_base_url()}/product/{res['equipId']}"
        return jsonify({"success": True, "equipId": res["equipId"], "txHash": res["txHash"], "qrUrl": qr_url})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/equipment/<int:equip_id>/toggle-sale", methods=["POST"])
def api_toggle_sale(equip_id):
    try:
        res = bc.toggle_sale(equip_id)
        return jsonify({"success": True, "txHash": res["txHash"]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/requests", methods=["GET"])
def api_get_requests():
    try:
        reqs = bc.get_all_requests()
        return jsonify({"success": True, "requests": reqs})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/request/create", methods=["POST"])
def api_create_request():
    data = request.get_json()
    try:
        res = bc.create_request(
            equip_id=data["equipId"],
            req_type=data["reqType"],
            requester=data["requester"].lower(),
            target_owner=data["targetOwner"].lower()
        )
        return jsonify({"success": True, "reqId": res["reqId"], "txHash": res["txHash"]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/request/respond", methods=["POST"])
def api_respond_request():
    data = request.get_json()
    try:
        res = bc.respond_request(req_id=data["reqId"], accept=data["accept"])
        return jsonify({"success": True, "txHash": res["txHash"]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@main_bp.route("/api/qr")
def api_generate_qr():
    target_url = request.args.get("url", "")
    img = qrcode.make(target_url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


@main_bp.route("/api/maintenance/unverified", methods=["POST"])
def api_add_unverified_log():
    data = request.get_json()
    try:
        res = bc.add_unverified_log(
            req_id=data.get("reqId", 0),
            equip_id=data["equipId"],
            repairman=data.get("repairman", "Kunal"),
            work_details=data["workDetails"]
        )
        return jsonify({"success": True, "txHash": res["txHash"]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
