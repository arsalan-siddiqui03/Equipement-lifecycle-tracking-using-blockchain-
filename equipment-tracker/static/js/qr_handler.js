function renderStaticQR(containerId, qrUrl, size = 180, allowDownload = false, fileName = "equipment_qr.png") {
    const container = document.getElementById(containerId);
    if (!container) return;

    const imgSrc = `/api/qr?url=${encodeURIComponent(qrUrl)}`;
    container.innerHTML = `<img src="${imgSrc}" width="${size}" height="${size}" alt="Equipment QR" style="display:block;border-radius:6px;">`;

    if (allowDownload) {
        container.style.cursor = "pointer";
        container.title = "Double-click to download QR Code";
        container.ondblclick = function () {
            const link = document.createElement("a");
            link.href = imgSrc;
            link.download = fileName;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        };
    } else {
        container.style.cursor = "default";
        container.title = "";
        container.ondblclick = null;
    }
}
