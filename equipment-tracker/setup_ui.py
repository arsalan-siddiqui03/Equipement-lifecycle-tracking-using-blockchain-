import os

os.makedirs("static/vendor", exist_ok=True)

bootstrap_css = """
*,*::before,*::after{box-sizing:border-box}
body{margin:0;line-height:1.5}
.container{width:100%;max-width:1140px;margin:0 auto;padding:0 15px}
.row{display:flex;flex-wrap:wrap;margin:-0.75rem}
.row>*{padding:0.75rem;width:100%}
.g-2{margin:-0.25rem}.g-2>*{padding:0.25rem}
.g-3{margin:-0.5rem}.g-3>*{padding:0.5rem}
.g-4{margin:-0.75rem}.g-4>*{padding:0.75rem}
@media(min-width:576px){
  .col-sm-4{width:33.333%}
  .flex-sm-row{flex-direction:row!important}
  .align-items-sm-center{align-items:center!important}
}
@media(min-width:768px){
  .col-md-4{width:33.333%}.col-md-5{width:41.666%}.col-md-6{width:50%}.col-md-7{width:58.333%}.col-md-8{width:66.666%}
  .justify-content-md-end{justify-content:flex-end!important}
  .text-md-end{text-align:right!important}
  .ps-md-4{padding-left:1.5rem!important}
}
@media(min-width:992px){
  .col-lg-3{width:25%}.col-lg-5{width:41.666%}.col-lg-7{width:58.333%}
  .p-lg-5{padding:2.5rem!important}
}
.col-6{width:50%}.col-12{width:100%}
.d-flex{display:flex!important}.d-inline-block{display:inline-block!important}.d-block{display:block!important}.d-none{display:none!important}
.flex-column{flex-direction:column!important}.flex-grow-1{flex-grow:1!important}
.align-items-center{align-items:center!important}.align-items-start{align-items:flex-start!important}
.justify-content-center{justify-content:center!important}.justify-content-between{justify-content:space-between!important}
.gap-2{gap:0.5rem!important}.gap-3{gap:1rem!important}
.min-vh-100{min-height:100vh!important}.h-100{height:100%!important}.w-100{width:100%!important}.w-auto{width:auto!important}
.p-2{padding:0.5rem!important}.p-3{padding:1rem!important}.p-4{padding:1.5rem!important}
.py-0{padding-top:0!important;padding-bottom:0!important}.py-1{padding-top:0.25rem!important;padding-bottom:0.25rem!important}.py-2{padding-top:0.5rem!important;padding-bottom:0.5rem!important}.py-3{padding-top:1rem!important;padding-bottom:1rem!important}
.px-2{padding-left:0.5rem!important;padding-right:0.5rem!important}.px-3{padding-left:1rem!important;padding-right:1rem!important}.px-4{padding-left:1.5rem!important;padding-right:1.5rem!important}
.pt-0{padding-top:0!important}.pt-2{padding-top:0.5rem!important}.pt-3{padding-top:1rem!important}.pb-4{padding-bottom:1.5rem!important}
.m-0{margin:0!important}.mb-0{margin-bottom:0!important}.mb-1{margin-bottom:0.25rem!important}.mb-2{margin-bottom:0.5rem!important}.mb-3{margin-bottom:1rem!important}.mb-4{margin-bottom:1.5rem!important}.mb-5{margin-bottom:2.5rem!important}
.mt-1{margin-top:0.25rem!important}.mt-2{margin-top:0.5rem!important}.mt-3{margin-top:1rem!important}
.ms-1{margin-left:0.25rem!important}.ms-2{margin-left:0.5rem!important}.me-1{margin-right:0.25rem!important}.me-2{margin-right:0.5rem!important}.mx-auto{margin-left:auto!important;margin-right:auto!important}
.text-center{text-align:center!important}.text-end{text-align:right!important}.text-decoration-none{text-decoration:none!important}.text-break{word-break:break-word!important}
.fw-bold{font-weight:700!important}.fw-semibold{font-weight:600!important}.small{font-size:0.875rem!important}.fs-5{font-size:1.25rem!important}.display-6{font-size:2.1rem;line-height:1.2}
.text-white{color:#fff!important}.text-white-50{color:rgba(255,255,255,0.68)!important}.text-muted{color:#6c7c79!important}.text-dark{color:#1f2e2c!important}.text-warning{color:#d4a343!important}
.bg-white{background:#fff!important}.bg-light{background:#f8f9fa!important}.bg-success{background:#198754!important;color:#fff!important}.bg-danger{background:#dc3545!important;color:#fff!important}.bg-primary{background:#0d6efd!important;color:#fff!important}.bg-secondary{background:#6c757d!important;color:#fff!important}.bg-warning{background:#ffc107!important;color:#111!important}.bg-info{background:#0dcaf0!important}
.border{border:1px solid #dce3e1!important}.border-0{border:0!important}.border-top{border-top:1px solid #dce3e1!important}.border-bottom{border-bottom:1px solid #dce3e1!important}.border-warning{border-color:#ffc107!important}
.rounded{border-radius:8px!important}.rounded-3{border-radius:14px!important}.rounded-pill{border-radius:50px!important}.shadow{box-shadow:0 10px 30px rgba(0,0,0,0.12)!important}.shadow-sm{box-shadow:0 4px 12px rgba(0,0,0,0.06)!important}
.badge{display:inline-block;padding:0.35em 0.65em;font-size:0.75em;font-weight:700;line-height:1;border-radius:6px}
.btn{display:inline-block;padding:0.45rem 1rem;font-size:0.9rem;text-align:center;cursor:pointer;border:1px solid transparent;border-radius:8px;text-decoration:none}
.btn-sm{padding:0.32rem 0.75rem;font-size:0.82rem}
.btn-outline-light{border-color:rgba(255,255,255,0.5);color:#fff;background:transparent}
.btn-outline-danger{border-color:#dc3545;color:#dc3545;background:transparent}.btn-outline-danger:hover{background:#dc3545;color:#fff}
.btn-outline-secondary{border-color:#6c757d;color:#6c757d;background:transparent}
.btn-outline-primary{border-color:#0d6efd;color:#0d6efd;background:transparent}
.btn-success{background:#198754;color:#fff}.btn-warning{background:#ffc107;color:#111}.btn-secondary{background:#6c757d;color:#fff}
.form-label{display:block;margin-bottom:0.35rem}.form-control,.form-select{display:block;width:100%;background:#fff}
.form-select-sm{padding:0.28rem 0.65rem;font-size:0.85rem}
.form-check{display:flex;align-items:center;gap:0.5rem}.form-check-input{width:2.2em;height:1.15em;cursor:pointer}
.alert{padding:0.85rem 1rem;border-radius:12px;border:1px solid transparent}
.alert-success{background:#eaf7ef;border-color:#bce3cb;color:#145c32}
.alert-warning{background:#fff9e6;border-color:#f5dfa3;color:#7a5800}
.alert-danger{background:#fdecea;border-color:#f5c2c7;color:#842029}
.alert-secondary{background:#f1f3f5;border-color:#dee2e6;color:#495057}
.modal{position:fixed;inset:0;background:rgba(0,0,0,0.55);display:none;align-items:center;justify-content:center;z-index:1050;padding:1rem}
.modal.show{display:flex!important}
.modal-dialog{width:100%;max-width:480px}.modal-content{background:#fff;border-radius:16px;overflow:hidden}
.modal-header,.modal-footer{padding:1rem 1.25rem;display:flex;align-items:center;justify-content:space-between}.modal-body{padding:1.25rem}
.btn-close{background:transparent;border:none;color:#fff;font-size:1.3rem;cursor:pointer}.btn-close::before{content:'×'}
"""

icons_css = """
.bi{display:inline-block;font-style:normal}
.bi-person-fill::before{content:"👤"}
.bi-shield-check::before{content:"🛡️"}
.bi-building-gear::before{content:"🏭"}
.bi-person-badge::before{content:"🧑"}
.bi-person-check::before{content:"🧑‍💼"}
.bi-tools::before{content:"🔧"}
.bi-qr-code-scan::before{content:"📷"}
.bi-qr-code::before{content:"🏁"}
.bi-plus-square::before{content:"➕"}
.bi-cpu::before{content:"⚙️"}
.bi-inbox::before{content:"📥"}
.bi-arrow-left-circle::before{content:"⬅️"}
.bi-arrow-clockwise::before{content:"🔄"}
.bi-wrench-adjustable::before{content:"🛠️"}
.bi-hdd-stack::before{content:"🖥️"}
.bi-shield-lock-fill::before{content:"🔒"}
.bi-diagram-3-fill::before{content:"🔗"}
.bi-arrow-right::before{content:"→"}
.bi-hand-index-thumb::before{content:"👆"}
"""

bootstrap_js = """
window.bootstrap = {
  Modal: class {
    constructor(el) { this.el = el; }
    show() { this.el.classList.add("show"); }
    hide() { this.el.classList.remove("show"); }
    static getInstance(el) { return new this(el); }
  }
};
document.addEventListener("click", function(e) {
  if (e.target.matches("[data-bs-dismiss='modal']")) {
    e.target.closest(".modal").classList.remove("show");
  }
});
"""

with open("static/vendor/bootstrap.min.css", "w", encoding="utf-8") as f:
    f.write(bootstrap_css.strip())

with open("static/vendor/bootstrap-icons.min.css", "w", encoding="utf-8") as f:
    f.write(icons_css.strip())

with open("static/vendor/bootstrap.bundle.min.js", "w", encoding="utf-8") as f:
    f.write(bootstrap_js.strip())

print("SUCCESS: Offline UI files generated cleanly!")
qrcode_js = """
window.QRCode = function(el, opts) {
  const size = (opts && opts.width) || 180;
  const text = (opts && opts.text) || "";
  const qr = qrcode(0, 'M');
  qr.addData(text);
  qr.make();
  const count = qr.getModuleCount();
  const cell = Math.floor(size / count);
  const actual = cell * count;
  const canvas = document.createElement("canvas");
  canvas.width = actual;
  canvas.height = actual;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, actual, actual);
  ctx.fillStyle = "#111827";
  for (let r = 0; r < count; r++) {
    for (let c = 0; c < count; c++) {
      if (qr.isDark(r, c)) ctx.fillRect(c * cell, r * cell, cell, cell);
    }
  }
  el.innerHTML = "";
  el.appendChild(canvas);
};
window.QRCode.CorrectLevel = { H: 2 };
"""
