"""FastAPI entrypoint for PhishLens internal ML inference service."""

from fastapi import FastAPI, File, HTTPException, Response, UploadFile

from services.inference.app.model_loader import get_load_status, get_predictor
from services.inference.app.schemas import ModelInfoResponse, PredictRequest, PredictResponse
from src.email_analyzer import MAX_EML_BYTES, parse_eml_bytes
from src.explainability import find_suspicious_phrases, generate_explanation
from src.preprocessing import validate_input_text
from src.qr_scanner import decode_qr_bytes
from src.report_generator import generate_threat_pdf
from src.risk_scoring import calculate_risk
from src.schemas import AnalysisResponse
from src.url_inspector import extract_urls, inspect_urls

app = FastAPI(title="PhishLens Inference Service", version="0.1.0", docs_url=None, redoc_url=None)


@app.get("/health")
def health() -> dict:
    loaded, err = get_load_status()
    if not loaded:
        raise HTTPException(status_code=503, detail=f"Model unavailable: {err}")
    return {"status": "healthy", "model_loaded": True}


@app.get("/internal/v1/model-info", response_model=ModelInfoResponse)
def model_info() -> ModelInfoResponse:
    loaded, _ = get_load_status()
    if not loaded:
        raise HTTPException(status_code=503, detail="Model not loaded")
    pred = get_predictor()
    return ModelInfoResponse(
        model_version=pred.model_version,
        model_loaded=True,
        threshold=pred.threshold,
        model_type="TF-IDF + LogisticRegression",
    )


@app.post("/internal/v1/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> PredictResponse:
    ok, err = validate_input_text(req.text)
    if not ok:
        raise HTTPException(status_code=400, detail=err)
    predictor = get_predictor()
    pred = predictor.predict(req.text)
    urls = inspect_urls(req.text)
    risk = calculate_risk(pred, urls)
    phrases = find_suspicious_phrases(req.text)
    return PredictResponse(
        label=pred.label,
        probability=pred.probability,
        threshold=pred.threshold,
        model_version=pred.model_version,
        text_score=risk.text_score,
        url_score=risk.url_score,
        combined_score=risk.combined_score,
        risk_band=risk.risk_band,
        suspicious_phrases=phrases,
    )


@app.post("/internal/v1/email")
async def analyze_email(file: UploadFile = File(...)) -> dict:
    raw = await file.read()
    if len(raw) > MAX_EML_BYTES:
        raise HTTPException(status_code=400, detail="Email file too large.")
    try:
        eml = parse_eml_bytes(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    text = f"{eml.subject}\n{eml.body_text}".strip()
    predictor = get_predictor()
    pred = predictor.predict(text or "(empty)")
    urls = inspect_urls(text)
    risk = calculate_risk(pred, urls)
    phrases = find_suspicious_phrases(text)
    return {
        "subject": eml.subject,
        "from_display": eml.from_display,
        "from_address": eml.from_address,
        "reply_to": eml.reply_to,
        "return_path": eml.return_path,
        "date": eml.date,
        "message_id": eml.message_id,
        "received_count": eml.received_count,
        "spf": eml.spf_status,
        "dkim": eml.dkim_status,
        "dmarc": eml.dmarc_status,
        "reply_to_mismatch": eml.reply_to_mismatch,
        "warnings": eml.warnings,
        "attachments": eml.attachments,
        "suspicious_phrases": phrases,
        "urls": [
            {
                "url": u.url,
                "hostname": u.hostname,
                "risk_score": u.risk_score,
                "indicators": [i.name for i in u.indicators],
            }
            for u in urls
        ],
        "label": pred.label,
        "probability": pred.probability,
        "text_score": risk.text_score,
        "url_score": risk.url_score,
        "combined_score": risk.combined_score,
        "risk_band": risk.risk_band,
        "model_version": pred.model_version,
        "threshold": pred.threshold,
    }


@app.post("/internal/v1/qr")
async def analyze_qr(file: UploadFile = File(...)) -> dict:
    raw = await file.read()
    try:
        payloads = decode_qr_bytes(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    results = []
    predictor = get_predictor()
    for p in payloads:
        urls = extract_urls(p)
        if urls:
            u_res = inspect_urls(p)
            pred = predictor.predict(p)
            risk = calculate_risk(pred, u_res)
            results.append({"payload": p, "has_url": True, "label": pred.label, "combined_score": risk.combined_score, "risk_band": risk.risk_band})
        else:
            results.append({"payload": p, "has_url": False})
    return {"payloads": results}


@app.post("/internal/v1/report")
def generate_report(req: PredictRequest) -> Response:
    predictor = get_predictor()
    pred = predictor.predict(req.text)
    urls = inspect_urls(req.text)
    risk = calculate_risk(pred, urls)
    expl = generate_explanation(predictor.pipeline, req.text, pred, risk, urls)
    analysis = AnalysisResponse(
        input_text=req.text,
        prediction=pred,
        risk=risk,
        urls=urls,
        explanation=expl,
        timestamp="generated",
    )
    pdf_bytes = generate_threat_pdf(analysis)
    return Response(content=pdf_bytes, media_type="application/pdf")
