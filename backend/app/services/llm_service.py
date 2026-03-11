import google.generativeai as genai
import json
from app.utils.config import settings
import logging

logger = logging.getLogger(__name__)

# Configure the Gemini API
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY is not set. API calls will fail.")

def generate_sales_summary(parsed_data: dict) -> dict:
    """
    Sends parsed sales data to Google Gemini API and returns a structured dictionary summary.
    """
    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing from configuration.")
        
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        You are an expert business analyst and sales strategist. Please review the following summary statistics and sample data from a recent sales report.
        
        Data Summary:
        {parsed_data['parsed_text']}
        
        Metrics:
        Total Sales: {parsed_data['metrics']['total_sales']}
        Average Sales: {parsed_data['metrics']['average_sales']}
        Top Product: {parsed_data['metrics']['top_product']}
        Lowest Product: {parsed_data['metrics']['lowest_product']}
        
        Task:
        Please provide a professional narrative sales summary and actionable recommendations based on the data.
        
        You MUST return ONLY a valid JSON object. Do not include markdown blocks or any other text.
        
        Format:
        {{
            "summary": "Your detailed narrative summary focusing on overall trends, revenue insights, and anomalies.",
            "recommendations": [
                "Actionable recommendation 1",
                "Actionable recommendation 2"
            ]
        }}
        """
        
        response = model.generate_content(prompt)
        
        text = response.text.strip()
        if text.startswith('```json'): text = text[7:]
        if text.startswith('```'): text = text[3:]
        if text.endswith('```'): text = text[:-3]
        
        return json.loads(text.strip())
        
    except Exception as e:
        logger.error(f"Error generating summary from Gemini: {str(e)}")
        raise RuntimeError(f"Failed to generate sales narrative: {str(e)}")
