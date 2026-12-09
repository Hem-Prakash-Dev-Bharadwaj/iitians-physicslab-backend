"""FastAPI backend for GSEB Virtual Physics Lab (Code 055)."""

from __future__ import annotations

from dataclasses import asdict
import io
import os
from typing import Any, Dict, List, Literal, Optional, Union
import urllib.parse

from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import qrcode

from .database import (
    approve_payment_request,
    create_payment_request,
    get_user_active_access,
    init_db,
    list_payment_requests,
    list_sessions,
    save_session,
    set_payment_status,
    utr_exists,
)
from .notifications import send_admin_payment_alert
from .pdf_report import generate_ohms_law_pdf, generate_universal_practical_pdf
from .physics.circuit_solver import CircuitComponent, CircuitWire, solve_circuit
from .physics.connection_checker import check_ohms_law_connections

app = FastAPI(
    title="GSEB Virtual Physics Lab API",
    version="1.0.0",
    description="Real physics simulation & practical session API for GSEB Class 12 (Code 055).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


GSEB_PRACTICALS = [
    {"id": "ohms-law", "number": 1, "section": "A", "title": "Unknown Resistance by Ohm's Law", "title_hi": "Ohm's Law से अज्ञात प्रतिरोध", "status": "ready"},
    {"id": "meter-bridge-series", "number": 2, "section": "A", "title": "Series Combination of Resistances (Meter Bridge)", "title_hi": "Meter Bridge से Series Combination", "status": "planned"},
    {"id": "meter-bridge-parallel", "number": 3, "section": "A", "title": "Parallel Combination of Resistances (Meter Bridge)", "title_hi": "Meter Bridge से Parallel Combination", "status": "planned"},
    {"id": "galvanometer-resistance", "number": 4, "section": "A", "title": "Galvanometer Resistance & Figure of Merit", "title_hi": "Galvanometer का Resistance और Figure of Merit", "status": "planned"},
    {"id": "galvanometer-to-ammeter", "number": 5, "section": "A", "title": "Conversion of Galvanometer into Ammeter", "title_hi": "Galvanometer को Ammeter में बदलना", "status": "planned"},
    {"id": "galvanometer-to-voltmeter", "number": 6, "section": "A", "title": "Conversion of Galvanometer into Voltmeter", "title_hi": "Galvanometer को Voltmeter में बदलना", "status": "planned"},
    {"id": "sonometer-ac-frequency", "number": 7, "section": "A", "title": "Frequency of AC Mains using Sonometer", "title_hi": "Sonometer से AC की Frequency", "status": "planned"},
    {"id": "concave-mirror", "number": 8, "section": "B", "title": "Focal Length of Concave Mirror", "title_hi": "Concave Mirror की Focal Length", "status": "planned"},
    {"id": "convex-lens", "number": 9, "section": "B", "title": "Focal Length of Convex Lens", "title_hi": "Convex Lens की Focal Length", "status": "planned"},
    {"id": "convex-mirror", "number": 10, "section": "B", "title": "Focal Length of Convex Mirror", "title_hi": "Convex Mirror की Focal Length", "status": "planned"},
    {"id": "concave-lens", "number": 11, "section": "B", "title": "Focal Length of Concave Lens", "title_hi": "Concave Lens की Focal Length", "status": "planned"},
    {"id": "prism-refractive-index", "number": 12, "section": "B", "title": "Refractive Index of Prism Material", "title_hi": "Prism का Refractive Index", "status": "planned"},
    {"id": "glass-slab-microscope", "number": 13, "section": "B", "title": "Refractive Index of Glass Slab (Travelling Microscope)", "title_hi": "Glass Slab का Refractive Index", "status": "planned"},
    {"id": "liquid-refractive-index", "number": 14, "section": "B", "title": "Refractive Index of a Liquid", "title_hi": "Liquid का Refractive Index", "status": "planned"},
    {"id": "pn-junction-forward", "number": 15, "section": "B", "title": "P-N Junction Diode Forward Bias Characteristics", "title_hi": "P-N Junction Forward Bias", "status": "planned"},
    {"id": "pn-junction-reverse", "number": 16, "section": "B", "section_name": "Optics & Semiconductor", "title": "P-N Junction Diode Reverse Bias Characteristics", "title_hi": "P-N Junction Reverse Bias", "status": "planned"},
]


class ComponentIn(BaseModel):
    id: str
    type: Literal["battery", "resistor", "rheostat", "ammeter", "voltmeter", "key"]
    emf: float = 6.0
    internal_resistance: float = 0.5
    resistance: float = 5.0
    max_resistance: float = 20.0
    wiper_position: float = 0.5
    is_closed: bool = False
    least_count: float = 0.05
    zero_error: float = 0.0
    range_max: float = 5.0


class WireIn(BaseModel):
    id: str
    from_comp: str
    from_term: str
    to_comp: str
    to_term: str


class SimulateRequest(BaseModel):
    components: List[ComponentIn]
    wires: List[WireIn]
    enable_noise: bool = True


class SessionCreateRequest(BaseModel):
    student_name: str = "Student"
    roll_number: str = ""
    practical_id: str = "ohms-law"
    mode: Literal["learning", "practice", "exam"] = "learning"
    observations: List[Dict[str, Any]] = Field(default_factory=list)
    mean_resistance: Optional[float] = None
    slope_resistance: Optional[float] = None
    percentage_error: Optional[float] = None
    score: Optional[float] = None


class PdfReportRequest(BaseModel):
    student_name: str = "Student"
    roll_number: str = ""
    mode: str = "learning"
    observations: List[Dict[str, Any]]
    mean_resistance: float
    slope_resistance: Optional[float] = None
    true_resistance: Optional[float] = None
    percentage_error: Optional[float] = None
    ammeter_lc: float = 0.02
    voltmeter_lc: float = 0.05


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "service": "GSEB Virtual Physics Lab"}


@app.get("/api/practicals")
def get_practicals() -> Dict[str, Any]:
    return {"code": "055", "board": "GSEB", "practicals": GSEB_PRACTICALS}


@app.post("/api/simulate/ohms-law")
def simulate_ohms_law(req: SimulateRequest) -> Dict[str, Any]:
    comps = [CircuitComponent(**c.model_dump()) for c in req.components]
    wires = [CircuitWire(**w.model_dump()) for w in req.wires]

    sim = solve_circuit(comps, wires, enable_noise=req.enable_noise)
    check = check_ohms_law_connections(comps, wires)

    return {
        "simulation": {
            "node_voltages": sim.node_voltages,
            "terminal_to_node": sim.terminal_to_node,
            "branch_currents": sim.branch_currents,
            "instruments": {k: asdict(v) for k, v in sim.instruments.items()},
            "short_circuit": sim.short_circuit,
            "short_circuit_current": sim.short_circuit_current,
            "total_circuit_current": sim.total_circuit_current,
            "is_open_circuit": sim.is_open_circuit,
            "warnings": sim.warnings,
        },
        "connection_check": {
            "is_valid": check.is_valid,
            "can_measure": check.can_measure,
            "status_label": check.status_label,
            "issues": [asdict(i) for i in check.issues],
        },
    }


@app.post("/api/sessions")
def create_session(req: SessionCreateRequest) -> Dict[str, Any]:
    sid = save_session(
        student_name=req.student_name,
        roll_number=req.roll_number,
        practical_id=req.practical_id,
        mode=req.mode,
        observations=req.observations,
        mean_resistance=req.mean_resistance,
        slope_resistance=req.slope_resistance,
        percentage_error=req.percentage_error,
        score=req.score,
    )
    return {"id": sid, "status": "saved"}


@app.get("/api/sessions")
def get_sessions(practical_id: Optional[str] = None) -> Dict[str, Any]:
    return {"sessions": list_sessions(practical_id=practical_id)}


@app.post("/api/report/ohms-law/pdf")
def download_ohms_law_pdf(req: PdfReportRequest) -> Response:
    pdf_bytes = generate_ohms_law_pdf(
        student_name=req.student_name,
        roll_number=req.roll_number,
        mode=req.mode,
        observations=req.observations,
        mean_resistance=req.mean_resistance,
        slope_resistance=req.slope_resistance,
        true_resistance=req.true_resistance,
        percentage_error=req.percentage_error,
        ammeter_lc=req.ammeter_lc,
        voltmeter_lc=req.voltmeter_lc,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="GSEB_Ohms_Law_Practical_Report.pdf"'
        },
    )


class UniversalPdfRequest(BaseModel):
    practical_number: Union[int, str]
    title: str
    aim: str
    formula: str
    apparatus: List[str] = Field(default_factory=list)
    procedure_steps: List[str] = Field(default_factory=list)
    student_name: str = "Student"
    roll_number: str = ""
    mode: str = "learning"
    board: Literal["gseb", "cbse"] = "gseb"
    headers: List[str] = Field(default_factory=list)
    rows: List[List[str]] = Field(default_factory=list)
    calculations: List[str] = Field(default_factory=list)
    result_text: str = ""
    precautions: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)


@app.post("/api/report/pdf")
def download_universal_pdf(req: UniversalPdfRequest) -> Response:
    pdf_bytes = generate_universal_practical_pdf(
        practical_number=req.practical_number,
        title=req.title,
        aim=req.aim,
        formula=req.formula,
        apparatus=req.apparatus,
        procedure_steps=req.procedure_steps,
        student_name=req.student_name,
        roll_number=req.roll_number,
        mode=req.mode,
        headers=req.headers,
        rows=req.rows,
        calculations=req.calculations,
        result_text=req.result_text,
        precautions=req.precautions,
        errors=req.errors,
        board=req.board,
    )
    prefix = "CBSE_Code042" if req.board == "cbse" else "GSEB_Exp"
    safe_num = str(req.practical_number).replace(" ", "_")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{prefix}_{safe_num}_Report.pdf"'
        },
    )


ADMIN_SECRET = os.getenv("ADMIN_SECRET", "2427")


def _verify_admin(x_admin_key: Optional[str]) -> None:
    if not x_admin_key or x_admin_key != ADMIN_SECRET:
        raise HTTPException(status_code=401, detail="Invalid Admin Passcode")


class PaymentSubmitRequest(BaseModel):
    student_name: str
    contact: str
    board: Literal["gseb", "cbse"]
    plan_type: Literal["single", "all"]
    lab_id: str
    lab_title: str
    amount_inr: int
    utr_number: str
    receipt_data_url: str


class AdminApproveRequest(BaseModel):
    duration_months: int = Field(default=3, ge=1, le=36)


class AdminStatusRequest(BaseModel):
    status: Literal["ACTIVE", "INACTIVE", "PENDING"]


@app.get("/api/payments/qr")
def get_locked_upi_qr(plan_type: Literal["single", "all"] = "single") -> Response:
    """Generate a dynamic UPI QR code with locked exact amount (Rs. 50 or Rs. 500)."""
    amount = 500 if plan_type == "all" else 50
    upi_uri = (
        f"upi://pay?pa=7069700968@ptyes"
        f"&pn={urllib.parse.quote('little Bud')}"
        f"&am={amount}.00"
        f"&cu=INR"
        f"&tn={urllib.parse.quote(f'IITians Physics Lab Rs {amount}')}"
    )
    img = qrcode.make(upi_uri)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return Response(content=buf.getvalue(), media_type="image/png")


@app.post("/api/payments/submit")
def submit_payment(req: PaymentSubmitRequest) -> Dict[str, Any]:
    if not req.student_name.strip() or not req.contact.strip() or len(req.utr_number.strip()) < 6:
        raise HTTPException(status_code=400, detail="Name, Contact, and a valid UTR / Transaction ID (min 6 chars) are required.")
    if not req.receipt_data_url.startswith("data:image/") or len(req.receipt_data_url) < 500:
        raise HTTPException(status_code=400, detail="Valid payment receipt screenshot image is required.")
    expected_amount = 500 if req.plan_type == "all" else 50
    if req.amount_inr != expected_amount:
        raise HTTPException(status_code=400, detail=f"Invalid payment amount. Fixed amount for this plan is Rs. {expected_amount}.")
    if utr_exists(req.utr_number):
        raise HTTPException(status_code=400, detail="This UTR / Transaction ID has already been submitted.")
    req_id = create_payment_request(
        student_name=req.student_name,
        contact=req.contact,
        board=req.board,
        plan_type=req.plan_type,
        lab_id=req.lab_id,
        lab_title=req.lab_title,
        amount_inr=expected_amount,
        utr_number=req.utr_number,
        receipt_data_url=req.receipt_data_url,
    )
    send_admin_payment_alert(
        student_name=req.student_name.strip(),
        contact=req.contact.strip(),
        board=req.board,
        lab_title=req.lab_title,
        amount_inr=expected_amount,
        utr_number=req.utr_number.strip(),
        request_id=req_id,
    )
    return {
        "id": req_id,
        "status": "PENDING",
        "message": "Receipt uploaded! Pending Admin verification. Labs will activate once Admin approves.",
    }


@app.get("/api/access")
def check_user_access(contact: str = "") -> Dict[str, Any]:
    return get_user_active_access(contact)


@app.get("/api/admin/payments")
def admin_list_payments(x_admin_key: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    _verify_admin(x_admin_key)
    return {"payments": list_payment_requests()}


@app.post("/api/admin/payments/{request_id}/approve")
def admin_approve_payment(
    request_id: int,
    req: AdminApproveRequest,
    x_admin_key: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    _verify_admin(x_admin_key)
    updated = approve_payment_request(request_id, req.duration_months)
    if not updated:
        raise HTTPException(status_code=404, detail="Payment request not found")
    return {"payment": updated}


@app.post("/api/admin/payments/{request_id}/status")
def admin_set_payment_status(
    request_id: int,
    req: AdminStatusRequest,
    x_admin_key: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    _verify_admin(x_admin_key)
    updated = set_payment_status(request_id, req.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Payment request not found")
    return {"payment": updated}
