"""
AI Pipeline: Image → PaddleOCR + QR → OpenRouter (Gemini) → Validated JSON
"""
import json
import re
import logging
from pathlib import Path
import httpx
import numpy as np
import cv2

try:
    from paddleocr import PaddleOCR
    _ocr = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
except Exception:
    _ocr = None

from ..core.config import settings

logger = logging.getLogger(__name__)

FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com",
    "protonmail.com", "ymail.com", "rediffmail.com", "live.com", "msn.com",
    "aol.com", "zoho.com", "mail.com",
}

JOB_TITLE_LABELS = {
    "ceo": ["CEO", "Executive"],
    "cto": ["CTO", "Tech"],
    "cfo": ["CFO", "Finance"],
    "cro": ["CRO", "Sales"],
    "vp": ["VP", "Leadership"],
    "director": ["Director"],
    "manager": ["Manager"],
    "engineer": ["Engineer", "Tech"],
    "developer": ["Developer", "Tech"],
    "designer": ["Design"],
    "sales": ["Sales"],
    "marketing": ["Marketing"],
    "founder": ["Founder", "Startup"],
    "co-founder": ["Co-Founder", "Startup"],
    "partner": ["Partner"],
    "consultant": ["Consultant"],
    "recruiter": ["HR", "Talent"],
}


def detect_qr_codes(image_path: str) -> str:
    img = cv2.imread(image_path)
    if img is None:
        return ""
    detector = cv2.QRCodeDetector()
    ok, decoded_info, _, _ = detector.detectAndDecodeMulti(img)
    if ok and decoded_info:
        texts = [t.strip() for t in decoded_info if t.strip()]
        return "\n".join(texts)
    return ""


def preprocess_image(image_path: str) -> np.ndarray:
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.medianBlur(gray, 3)
    binary = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 8
    )
    return binary


def _ocr_result_to_lines(result, min_conf: float = 0.4) -> tuple[list[str], list[float]]:
    if not result or not result[0]:
        return [], []
    lines, confs = [], []
    for line in result[0]:
        text, conf = line[1]
        if conf >= min_conf:
            lines.append(text)
            confs.append(conf)
    return lines, confs


def run_ocr(image_path: str) -> tuple[str, float]:
    extra_lines: list[str] = []

    # QR code detection (runs regardless of OCR)
    try:
        qr_text = detect_qr_codes(image_path)
        if qr_text:
            extra_lines.append(f"[QR] {qr_text}")
            logger.info(f"QR code detected: {qr_text[:80]}")
    except Exception as e:
        logger.warning(f"QR detection failed: {e}")

    if _ocr is None:
        logger.warning("PaddleOCR not initialised — skipping OCR")
        if extra_lines:
            return "\n".join(extra_lines), 0.5
        return "", 0.0

    # Try original image first
    result = _ocr.ocr(image_path, cls=True)
    lines, confs = _ocr_result_to_lines(result, min_conf=0.4)

    # Fall back to preprocessed if original gives nothing
    if not lines:
        try:
            processed = preprocess_image(image_path)
            temp_path = image_path + "_processed.png"
            cv2.imwrite(temp_path, processed)
            result = _ocr.ocr(temp_path, cls=True)
            Path(temp_path).unlink(missing_ok=True)
            lines, confs = _ocr_result_to_lines(result, min_conf=0.4)
        except Exception as e:
            logger.warning(f"Preprocessing fallback failed: {e}")

    all_lines = lines + extra_lines
    if not all_lines:
        return "", 0.0

    raw_text = "\n".join(all_lines)
    avg_conf = sum(confs) / len(confs) if confs else 0.5
    logger.info(f"OCR: {len(lines)} text lines + {len(extra_lines)} QR, avg conf {avg_conf:.2f}")
    return raw_text, avg_conf


def _infer_missing_fields(extracted: dict) -> dict:
    """Fill obvious blanks using work-email domain logic."""
    result = dict(extracted)
    email = (result.get("email") or "").strip().lower()

    if "@" in email:
        domain = email.split("@", 1)[1]
        if domain not in FREE_EMAIL_DOMAINS:
            if not result.get("website"):
                result["website"] = domain
            if not result.get("company"):
                # Capitalise first label of the domain: nuralx.com → NuralX
                name_part = domain.split(".")[0]
                result["company"] = name_part.capitalize()

    return result


async def extract_with_llm(raw_text: str) -> dict:
    if not settings.OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is required for business card extraction")

    system_prompt = (
        "You are a precise business card data extraction engine. "
        "Your ONLY output must be a single valid JSON object with no extra text. "
        "Extract every field you can find. Apply these inference rules when a field "
        "is not explicitly stated:\n"
        "- If the email is a work email (not gmail/yahoo/hotmail/outlook/icloud/protonmail) "
        "and website is missing, set website to the email domain "
        "(e.g. john@acme.com → acme.com).\n"
        "- If company is missing but inferable from email domain, fill it in.\n"
        "- If a LinkedIn URL or handle is present in any form, capture it in 'linkedin'.\n"
        "- If an Instagram URL or @handle is present in any form, capture it in 'instagram'.\n"
        "- If a QR code value is prefixed with [QR], use its URL/text to fill relevant fields.\n"
        "Use null for any field that cannot be determined."
    )

    user_prompt = f"""Extract all contact information from the following business card text.

Card Text:
\"\"\"
{raw_text}
\"\"\"

Return exactly this JSON structure:
{{
  "name": "string or null",
  "email": "string or null",
  "phone": "string or null",
  "company": "string or null",
  "job_title": "string or null",
  "website": "string or null",
  "linkedin": "string or null",
  "instagram": "string or null",
  "address": "string or null",
  "department": "string or null"
}}"""

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.1,
        "top_p": 0.9,
        "max_tokens": 400,
    }

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://inai.app",
        "X-Title": "INAI Business Card Scanner",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(settings.OPENROUTER_URL, json=payload, headers=headers)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()

    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)

    json_match = re.search(r"\{.*\}", content, re.DOTALL)
    if not json_match:
        raise ValueError(f"LLM did not return valid JSON. Got: {content[:200]}")

    return json.loads(json_match.group())


def suggest_labels(job_title: str | None, company: str | None) -> list[str]:
    labels: list[str] = []
    if job_title:
        jt_lower = job_title.lower()
        for keyword, suggested in JOB_TITLE_LABELS.items():
            if keyword in jt_lower:
                labels.extend(suggested)
                break
    labels.append("New Contact")
    return list(dict.fromkeys(labels))[:4]


async def process_card(image_path: str, extra_text: str = "") -> dict:
    raw_text, ocr_confidence = run_ocr(image_path)

    # Combine with second-side text if provided
    if extra_text.strip():
        combined = f"{raw_text}\n{extra_text}".strip() if raw_text.strip() else extra_text.strip()
        raw_text = combined
        # Confidence is average of both sides — treat extra_text as full confidence
        ocr_confidence = max(ocr_confidence, 0.5)

    if not raw_text.strip():
        raw_text = "Unable to extract text from image"

    extracted = await extract_with_llm(raw_text)
    extracted = _infer_missing_fields(extracted)

    labels = suggest_labels(extracted.get("job_title"), extracted.get("company"))

    return {
        **extracted,
        "raw_text": raw_text,
        "extraction_confidence": round(ocr_confidence, 2),
        "suggested_labels": labels,
    }
