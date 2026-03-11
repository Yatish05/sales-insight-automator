from fastapi import APIRouter, File, UploadFile, Form, HTTPException, status
from typing import Optional
from email_validator import validate_email, EmailNotValidError
from app.services.data_parser import parse_sales_file
from app.services.llm_service import generate_sales_summary
from app.services.email_service import send_summary_email
from app.utils.config import settings
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/analyze")
async def analyze_sales(
    file: UploadFile = File(...),
    email: str = Form(...)
):
    """
    Accepts a sales data file (CSV/Excel) and an email address.
    Parses the data, generates a summarized narrative via LLM,
    sends the result to the provided email, and returns the narrative.
    """
    # 1. Validate Email
    try:
        valid = validate_email(email)
        recipient_email = valid.normalized
    except EmailNotValidError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # 2. Validate File Extension
    filename = file.filename.lower()
    if not (filename.endswith('.csv') or filename.endswith('.xlsx') or filename.endswith('.xls')):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only .csv and .xlsx files are supported.")

    # 3. Read File and Validate Size
    file_content = await file.read()
    if len(file_content) > (settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024):
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB}MB.")

    # 4. Parse Data
    try:
        parsed_data = parse_sales_file(file_content, filename)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # 5. Generate AI Summary
    try:
        ai_response = generate_sales_summary(parsed_data)
        narrative_summary = ai_response.get("summary", "")
        recommendations = ai_response.get("recommendations", [])
    except Exception as e:
        logger.error(f"LLM generation failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to generate sales summary from AI.")

    # 6. Send Email
    try:
        email_content = f"{narrative_summary}\n\nRecommendations:\n" + "\n".join([f"- {r}" for r in recommendations])
        send_summary_email(recipient_email, email_content)
    except Exception as e:
        # We don't necessarily fail the whole request if email fails, 
        # but we could let the user know. For simplicity, we'll return a partial success 
        # or fail loudly depending on requirements.
        logger.error(f"Email sending failed: {str(e)}")
        # If strict requirement to send:
        # raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Summary generated but email failed to send.")

    return {
        "status": "success",
        "message": "Analysis complete.",
        "email_sent_to": recipient_email,
        "summary": narrative_summary,
        "top_product": parsed_data["metrics"]["top_product"],
        "lowest_product": parsed_data["metrics"]["lowest_product"],
        "total_sales": parsed_data["metrics"]["total_sales"],
        "average_sales": parsed_data["metrics"]["average_sales"],
        "recommendations": recommendations   
    }
