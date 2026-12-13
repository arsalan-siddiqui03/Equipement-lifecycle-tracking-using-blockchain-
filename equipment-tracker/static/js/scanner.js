
let currentEquipment = null;
let kunalActiveReqId = null;
let kunalPollTimer = null;
let insightsTimers = [];

document.addEventListener("DOMContentLoaded", () => {
    const roleSelect = document.getElementById("role-selector");
    if (roleSelect && INITIAL_ROLE) {
        roleSelect.value = INITIAL_ROLE;
    }
    loadProductDetails();
});

function onRoleChange() {
    if (kunalPollTimer) {
        clearInterval(kunalPollTimer);
        kunalPollTimer = null;
    }
    kunalActiveReqId = null;
    renderRoleActions();
}

async function loadProductDetails() {
    try {
        const res = await fetch(`/api/equipment/${EQUIP_ID}`);
        const data = await res.json();

        if (!data.success) {
            const alertBox = document.getElementById("alert-banner");
            alertBox.className = "alert alert-danger fw-semibold text-center";
            alertBox.innerText = "Equipment not found on Blockchain.";
            return;
        }

        currentEquipment = data.equipment;
        renderProductUI();
    } catch (err) {
        console.error("Failed to fetch equipment:", err);
    }
}

function renderProductUI() {
    const eq = currentEquipment;

  
    const alertBox = document.getElementById("alert-banner");
    alertBox.className = `alert alert-${eq.alertLevel} fw-semibold text-center shadow-sm mb-3`;
    alertBox.innerText = eq.alertMessage;

   
    document.getElementById("prod-name").innerText = eq.name;
    document.getElementById("prod-serial").innerText = eq.serialNo;
    document.getElementById("prod-provider").innerText = eq.providerName;
    document.getElementById("prod-mfg").innerText = eq.mfgDate;
    document.getElementById("prod-owner").innerText = eq.currentOwner.toUpperCase();

    const warrantyBadge = document.getElementById("prod-warranty-badge");
    if (eq.warrantyStatus === "VALID") {
        warrantyBadge.className = "badge bg-success";
        warrantyBadge.innerText = `YES (${eq.warrantyYears} Yrs Valid)`;
    } else {
        warrantyBadge.className = "badge bg-danger";
        warrantyBadge.innerText = "VOID";
    }

    renderTimeline(eq);

    renderRoleActions();
}
/**
 * QR Scan Page Logic  */

function renderTimeline(eq) {
    const container = document.getElementById("timeline-container");
    container.innerHTML = "";

    eq.history.forEach((item, index) => {
        if (index > 0) {
            const arrowDiv = document.createElement("div");
            arrowDiv.className = "timeline-arrow";
            arrowDiv.innerHTML = "&#8595;";
            container.appendChild(arrowDiv);
        }

        let cardClass = "timeline-card card-neutral";
        let badgeHtml = `<span class="badge bg-secondary">Registered</span>`;

        if (item.eventType === "TRANSFER") {
            cardClass = "timeline-card card-transfer";
            badgeHtml = `<span class="badge bg-primary">Ownership Transfer</span>`;
        } else if (item.eventType === "SERVICE_VERIFIED") {
            cardClass = "timeline-card card-verified";
            badgeHtml = `<span class="badge bg-success">Verified Service Center</span>`;
        } else if (item.eventType === "SERVICE_UNVERIFIED") {
            cardClass = "timeline-card card-unverified";
            badgeHtml = `<span class="badge bg-warning text-dark">Unverified Mechanic (Warranty Void)</span>`;
        }

        const stepEl = document.createElement("div");
        stepEl.className = `${cardClass} p-3 rounded-3 shadow-sm`;
        stepEl.innerHTML = `
            <div class="d-flex justify-content-between align-items-center mb-1">
                <strong>${item.actorName.toUpperCase()}</strong>
                ${badgeHtml}
            </div>
            <div class="small text-dark mb-1">${item.details}</div>
            <div class="text-muted" style="font-size: 0.78rem;">Date: ${item.timestamp}</div>
        `;
        container.appendChild(stepEl);
    });
}

function renderRoleActions() {
    const actionArea = document.getElementById("role-action-area");
    actionArea.innerHTML = "";

    if (!currentEquipment) return;

    updateInsightsVisibility();

    const role = document.getElementById("role-selector").value.toLowerCase();
    const owner = currentEquipment.currentOwner.toLowerCase();

    if (role === "guest" || role === "manufacturer") {
        return;
    }

    if (role === "rahul" || role === "amit") {
        if (role === owner) {
            actionArea.innerHTML = `
                <button id="scan-maint-btn" class="btn btn-outline-primary w-100 fw-semibold"
                    onclick="sendAuthMaintenanceRequest('${role}')">
                    Request for Maintenance
                </button>
            `;
        } else {
            if (currentEquipment.onSale) {
                actionArea.innerHTML = `
                    <button id="scan-buy-btn" class="btn btn-success w-100 fw-semibold"
                        onclick="sendBuyRequest('${role}')">
                        Request to Purchase
                    </button>
                `;
            } else {
                actionArea.innerHTML = `
                    <div class="text-center text-muted small py-2 border rounded bg-light">
                        Machine is currently not listed for sale by owner.
                    </div>
                `;
            }
        }
        return;
    }


    if (role === "kunal") {
        actionArea.innerHTML = `
            <button id="kunal-req-btn" class="btn btn-warning w-100 fw-semibold"
                onclick="sendKunalServiceRequest()">
                Add Maintenance Record
            </button>
            <div id="kunal-wait-msg" class="text-center small text-muted mt-2 d-none">
                Waiting for owner (${owner.toUpperCase()}) to accept request...
            </div>
        `;
    }
}




async function sendBuyRequest(buyer) {
    const btn = document.getElementById("scan-buy-btn");
    btn.disabled = true;
    btn.innerText = "Sending Purchase Request...";

    try {
        const res = await fetch("/api/request/create", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                equipId: EQUIP_ID,
                reqType: "BUY",
                requester: buyer,
                targetOwner: currentEquipment.currentOwner
            })
        });
        const data = await res.json();
        if (data.success) {
            btn.className = "btn btn-secondary w-100";
            btn.innerText = "Purchase Request Sent to Owner";
        } else {
            alert("Error: " + data.error);
            btn.disabled = false;
        }
    } catch (err) {
        alert("Failed: " + err.message);
        btn.disabled = false;
    }
}

async function sendAuthMaintenanceRequest(ownerName) {
    const btn = document.getElementById("scan-maint-btn");
    btn.disabled = true;
    btn.innerText = "Sending Request...";

    try {
        const res = await fetch("/api/request/create", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                equipId: EQUIP_ID,
                reqType: "SERVICE_AUTH",
                requester: ownerName,
                targetOwner: "manufacturer"
            })
        });
        const data = await res.json();
        if (data.success) {
            btn.className = "btn btn-secondary w-100";
            btn.innerText = "Request sent, someone will come";
        } else {
            alert("Error: " + data.error);
            btn.disabled = false;
        }
    } catch (err) {
        alert("Failed: " + err.message);
        btn.disabled = false;
    }
}

async function sendKunalServiceRequest() {
    const btn = document.getElementById("kunal-req-btn");
    const waitMsg = document.getElementById("kunal-wait-msg");
    btn.disabled = true;
    btn.innerText = "Request Sent...";

    try {
        const res = await fetch("/api/request/create", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                equipId: EQUIP_ID,
                reqType: "SERVICE_UNAUTH",
                requester: "kunal",
                targetOwner: currentEquipment.currentOwner
            })
        });
        const data = await res.json();
        if (data.success) {
            kunalActiveReqId = data.reqId;
            waitMsg.classList.remove("d-none");
            startKunalApprovalPolling();
        } else {
            alert("Error: " + data.error);
            btn.disabled = false;
        }
    } catch (err) {
        alert("Failed: " + err.message);
        btn.disabled = false;
    }
}

function startKunalApprovalPolling() {
    if (kunalPollTimer) clearInterval(kunalPollTimer);

    kunalPollTimer = setInterval(async () => {
        if (!kunalActiveReqId) return;
        try {
            const res = await fetch("/api/requests");
            const data = await res.json();
            if (!data.success) return;

            const myReq = data.requests.find(r => r.reqId === kunalActiveReqId);
            if (!myReq) return;

            if (myReq.status === "ACCEPTED") {
                clearInterval(kunalPollTimer);
                kunalPollTimer = null;
                openKunalLogModal();
            } else if (myReq.status === "REJECTED") {
                clearInterval(kunalPollTimer);
                kunalPollTimer = null;
                document.getElementById("kunal-wait-msg").innerText = "Owner rejected the maintenance request.";
            }
        } catch (e) {
            console.error("Polling error:", e);
        }
    }, 2500);
}

function openKunalLogModal() {
    document.getElementById("modal-repairman").value = "Kunal";
    document.getElementById("modal-datetime").value = new Date().toLocaleString();
    document.getElementById("modal-machine").value = currentEquipment.name;
    document.getElementById("modal-provider").value = currentEquipment.providerName;
    document.getElementById("modal-work-details").value = "";

    const modalEl = document.getElementById("kunalLogModal");
    const bsModal = new bootstrap.Modal(modalEl);
    bsModal.show();
}

async function submitKunalMaintenanceLog(event) {
    event.preventDefault();
    const workDetails = document.getElementById("modal-work-details").value.trim();
    if (!workDetails) return;

    const submitBtn = document.getElementById("modal-submit-btn");
    submitBtn.disabled = true;
    submitBtn.innerText = "Logging to Blockchain...";

    try {
        const res = await fetch("/api/maintenance/unverified", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                reqId: kunalActiveReqId,
                equipId: EQUIP_ID,
                repairman: "Kunal",
                workDetails: workDetails
            })
        });
        const data = await res.json();

        if (data.success) {
            const modalEl = document.getElementById("kunalLogModal");
            const bsModal = bootstrap.Modal.getInstance(modalEl);
            if (bsModal) bsModal.hide();

            kunalActiveReqId = null;
            await loadProductDetails();
        } else {
            alert("Blockchain Error: " + data.error);
        }
    } catch (err) {
        alert("Failed to submit log: " + err.message);
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerText = "Submit Maintenance Log";
    }
}



function toggleInsightsDrawer(open) {
    const drawer = document.getElementById("insights-drawer");
    const backdrop = document.getElementById("insights-backdrop");
    if (!drawer || !backdrop) return;

    if (open) {
        drawer.classList.add("open");
        backdrop.classList.remove("d-none");
        startInsightsSequence();
    } else {
        drawer.classList.remove("open");
        backdrop.classList.add("d-none");
        clearInsightsTimers();
        resetInsightsPresentation();
    }
}

function clearInsightsTimers() {
    insightsTimers.forEach(timer => clearTimeout(timer));
    insightsTimers = [];
}

function resetInsightsPresentation() {
    document.getElementById("health-loading").classList.remove("d-none");
    document.getElementById("health-details").classList.add("d-none");
    document.getElementById("verdict-card").classList.add("d-none");
    document.getElementById("verdict-loading").classList.remove("d-none");
    document.getElementById("verdict-details").classList.add("d-none");
    document.getElementById("risk-card").classList.add("d-none");
    document.getElementById("risk-loading").classList.remove("d-none");
    document.getElementById("risk-details").classList.add("d-none");
    document.getElementById("curve-card").classList.add("d-none");
    document.getElementById("curve-loading").classList.remove("d-none");
    document.getElementById("curve-details").classList.add("d-none");
}

function startInsightsSequence() {
    clearInsightsTimers();
    resetInsightsPresentation();

    insightsTimers.push(setTimeout(() => {
        const role = document.getElementById("role-selector").value.toLowerCase();
        if (!currentEquipment || !currentEquipment.analytics) {
            document.getElementById("health-loading").innerText = "Analytics are unavailable.";
            return;
        }

        renderAnalyticsWidgets(currentEquipment.analytics, role);
        document.getElementById("health-loading").classList.add("d-none");
        document.getElementById("health-details").classList.remove("d-none");
        document.getElementById("verdict-card").classList.remove("d-none");
    }, 28000));

    insightsTimers.push(setTimeout(() => {
        if (!currentEquipment || !currentEquipment.analytics) return;

        document.getElementById("verdict-loading").classList.add("d-none");
        document.getElementById("verdict-details").classList.remove("d-none");
        document.getElementById("risk-card").classList.remove("d-none");
        document.getElementById("curve-card").classList.remove("d-none");
    }, 30000));

    insightsTimers.push(setTimeout(() => {
        if (!currentEquipment || !currentEquipment.analytics) return;

        document.getElementById("risk-loading").classList.add("d-none");
        document.getElementById("risk-details").classList.remove("d-none");
        document.getElementById("curve-loading").classList.add("d-none");
        document.getElementById("curve-details").classList.remove("d-none");
    }, 35000));
}

function updateInsightsVisibility() {
    const edgeBtn = document.getElementById("insights-edge-btn");
    if (!edgeBtn) return;

    const role = document.getElementById("role-selector").value.toLowerCase();
    if (role === "rahul" || role === "amit") {
        edgeBtn.classList.remove("d-none");
    } else {
        edgeBtn.classList.add("d-none");
        toggleInsightsDrawer(false);
    }
}

function renderAnalyticsWidgets(analytics, role) {
    const owner = currentEquipment.currentOwner.toLowerCase();

    
    const score = analytics.healthScore;
    const arc = document.getElementById("gauge-arc");
    const needle = document.getElementById("gauge-needle");
    const scoreText = document.getElementById("gauge-score-text");
    const gaugeLabel = document.getElementById("gauge-label");

    const offset = 251.2 - (251.2 * score) / 100;
    const angle = -90 + (180 * score) / 100;

    let color = "#1e874b";
    let label = "Optimal Operating Condition";
    if (score < 55) {
        color = "#c93b3b";
        label = "Critical Wear / Service Overdue";
    } else if (score < 80) {
        color = "#d4a343";
        label = "Moderate Wear / Maintenance Due Soon";
    }

    arc.style.strokeDashoffset = offset;
    arc.style.stroke = color;
    needle.style.transform = `rotate(${angle}deg)`;
    scoreText.textContent = `${score}%`;
    gaugeLabel.innerText = label;

   
    const heading = document.getElementById("verdict-heading");
    const badge = document.getElementById("verdict-badge");
    const reason = document.getElementById("verdict-reason");

    heading.innerText = (role === owner) ? "Asset Resale Condition" : "Should You Buy?";
    badge.className = `badge bg-${analytics.verdictLevel} px-3 py-2 mb-2 w-100 text-center`;
    badge.innerText = analytics.verdict;
    reason.innerText = analytics.verdictReason;

    const risk = analytics.breakdownRisk;
    const riskText = document.getElementById("risk-pct-text");
    const riskBar = document.getElementById("risk-fill-bar");

    let riskColor = "#1e874b";
    if (risk >= 65) riskColor = "#c93b3b";
    else if (risk >= 35) riskColor = "#d4a343";

    riskText.innerText = `${risk}%`;
    riskText.style.color = riskColor;
    riskBar.style.width = `${risk}%`;
    riskBar.style.backgroundColor = riskColor;

   
    renderDepreciationAreaChart(analytics.depreciationCurve || []);
}

function renderDepreciationAreaChart(points) {
    const svg = document.getElementById("depreciation-svg");
    const pill = document.getElementById("current-val-pill");
    if (!svg || points.length === 0) return;

    const latestVal = points[points.length - 1].value;
    pill.innerText = `${latestVal}% Value`;

    const w = 260, h = 110;
    const padL = 18, padR = 18, padT = 16, padB = 22;
    const plotW = w - padL - padR;
    const plotH = h - padT - padB;

    const coords = points.map((pt, i) => {
        const x = points.length === 1
            ? padL + plotW / 2
            : padL + (i / (points.length - 1)) * plotW;
        const y = padT + plotH - (pt.value / 100) * plotH;
        return { x, y, label: pt.label, value: pt.value };
    });

    const linePts = coords.map(c => `${c.x.toFixed(1)},${c.y.toFixed(1)}`).join(" ");
    const areaPts = `${coords[0].x.toFixed(1)},${padT + plotH} ${linePts} ${coords[coords.length - 1].x.toFixed(1)},${padT + plotH}`;

    const strokeColor = latestVal < 55 ? "#c93b3b" : (latestVal < 80 ? "#d4a343" : "#1e874b");

    let dotsHtml = "";
    coords.forEach(c => {
        dotsHtml += `
            <circle cx="${c.x.toFixed(1)}" cy="${c.y.toFixed(1)}" r="3.5" fill="${strokeColor}" stroke="#ffffff" stroke-width="1.5"/>
            <text x="${c.x.toFixed(1)}" y="${(c.y - 6).toFixed(1)}" text-anchor="middle" font-size="8.5" font-weight="700" fill="#1f2e2c">${c.value}%</text>
            <text x="${c.x.toFixed(1)}" y="${h - 5}" text-anchor="middle" font-size="8" fill="#6c7c79">${c.label}</text>
        `;
    });

    svg.innerHTML = `
        <line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#dce3e1" stroke-width="1"/>
        <polygon points="${areaPts}" fill="${strokeColor}" fill-opacity="0.16"/>
        <polyline points="${linePts}" fill="none" stroke="${strokeColor}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
        ${dotsHtml}
    `;
}
