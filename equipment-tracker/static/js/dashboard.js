

function showSection(sectionId, btnEl) {
    document.querySelectorAll(".dash-section").forEach(sec => sec.classList.add("d-none"));
    const target = document.getElementById(sectionId);
    if (target) target.classList.remove("d-none");

    document.querySelectorAll(".sidebar-btn").forEach(btn => btn.classList.remove("active"));
    if (btnEl) btnEl.classList.add("active");
}

function toggleCardQR(equipId, qrUrl) {
    const infoBox = document.getElementById(`info-box-${equipId}`);
    const qrBox = document.getElementById(`qr-box-${equipId}`);
    const btn = document.getElementById(`qr-btn-${equipId}`);

    if (!infoBox || !qrBox) return;

    const isShowingQR = !qrBox.classList.contains("d-none");
    if (isShowingQR) {
        qrBox.classList.add("d-none");
        infoBox.classList.remove("d-none");
        if (btn) btn.innerText = "Show QR Code";
    } else {
        infoBox.classList.add("d-none");
        qrBox.classList.remove("d-none");
        if (btn) btn.innerText = "Show Details";
        renderStaticQR(`qr-canvas-${equipId}`, qrUrl, 150, false);
    }
}

async function handleCreateEquipment(event) {
    event.preventDefault();
    const submitBtn = document.getElementById("create-submit-btn");
    submitBtn.disabled = true;
    submitBtn.innerText = "Saving to Blockchain...";

    const payload = {
        name: document.getElementById("eq-name").value.trim(),
        serialNo: document.getElementById("eq-serial").value.trim(),
        mfgDate: document.getElementById("eq-mfg").value,
        providerName: document.getElementById("eq-provider").value.trim(),
        warrantyYears: parseInt(document.getElementById("eq-warranty").value, 10),
        nextMaintenanceDate: document.getElementById("eq-next-maint").value,
        onSale: document.getElementById("eq-onsale").checked
    };

    try {
        const res = await fetch("/api/equipment/create", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await res.json();

        if (data.success) {
            const qrCard = document.getElementById("generated-qr-panel");
            qrCard.classList.remove("d-none");
            document.getElementById("generated-qr-url").innerText = data.qrUrl;
            renderStaticQR(
                "generated-qr-container",
                data.qrUrl,
                200,
                true,
                `${payload.serialNo}_QR.png`
            );
            loadDashboardData();
        } else {
            alert("Blockchain Error: " + data.error);
        }
    } catch (err) {
        alert("Request failed: " + err.message);
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerText = "Generate QR Code";
    }
}

async function handleToggleSale(equipId) {
    try {
        const res = await fetch(`/api/equipment/${equipId}/toggle-sale`, { method: "POST" });
        const data = await res.json();
        if (data.success) {
            loadDashboardData();
        } else {
            alert("Error toggling sale: " + data.error);
        }
    } catch (err) {
        alert("Network error: " + err.message);
    }
}

async function handleOwnerMaintenanceRequest(equipId, requesterName, btnEl) {
    if (btnEl) {
        btnEl.disabled = true;
        btnEl.innerText = "Sending...";
    }

    try {
        const res = await fetch("/api/request/create", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                equipId: equipId,
                reqType: "SERVICE_AUTH",
                requester: requesterName,
                targetOwner: "manufacturer"
            })
        });
        const data = await res.json();
        if (data.success) {
            if (btnEl) {
                btnEl.className = "btn btn-sm btn-secondary w-100 mt-2";
                btnEl.innerText = "Request sent, someone will come";
            }
        } else {
            alert("Error: " + data.error);
            if (btnEl) btnEl.disabled = false;
        }
    } catch (err) {
        alert("Failed: " + err.message);
        if (btnEl) btnEl.disabled = false;
    }
}

async function handleRespondRequest(reqId, accept) {
    try {
        const res = await fetch("/api/request/respond", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ reqId: reqId, accept: accept })
        });
        const data = await res.json();
        if (data.success) {
            loadDashboardData();
        } else {
            alert("Error processing request: " + data.error);
        }
    } catch (err) {
        alert("Network error: " + err.message);
    }
}
