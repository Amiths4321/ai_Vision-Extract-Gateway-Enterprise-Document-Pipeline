import httpx
import json
import base64
from config import settings

class AIEngine:
    @staticmethod
    async def classify_and_extract(filename: str, file_bytes: bytes, is_image: bool) -> tuple:
        system_prompt = (
            "You are an expert multi-modal document parsing model. Read and analyze the text or image provided. "
            "Determine the document category ('Invoice/Receipt', 'Resume/CV', 'Government ID', or 'General Document'). "
            "Extract key metadata tags: primary_email, detected_date, financial_marker. "
            "Return the output STRICTLY as a valid JSON object matching this structure: "
            '{"category": "string", "primary_email": "string", "detected_date": "string", "financial_marker": "string"}'
        )

        payload = {
            "model": "qwen2.5-vl:latest",
            "stream": False,
            "format": "json"
        }

        if is_image:
            base64_image = base64.b64encode(file_bytes).decode("utf-8")
            payload["prompt"] = f"{system_prompt}\n\nAnalyze this uploaded image file: {filename}"
            payload["images"] = [base64_image]
        else:
            try:
                text_content = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                text_content = "[Binary Metadata Stream Content]"
            
            payload["prompt"] = f"{system_prompt}\n\nDocument Filename: {filename}\nDocument Content:\n{text_content}"

        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                response = await client.post(settings.REMOTE_GPU_URL, json=payload)
                if response.status_code == 200:
                    result = response.json()
                    ai_response = json.loads(result.get("response", "{}"))
                    
                    category = ai_response.get("category", "General Document")
                    metadata = {
                        "primary_email": ai_response.get("primary_email", "None Detected"),
                        "detected_date": ai_response.get("detected_date", "None Detected"),
                        "financial_marker": ai_response.get("financial_marker", "None Detected"),
                        "word_count": "Visual/PDF Analysis Enabled" if is_image else len(text_content.split())
                    }
                    return category, json.dumps(metadata)
        except Exception as e:
            # Log structured error array trace back
            pass
            
        return "General Document (Fallback)", json.dumps({"status": "Remote GPU Connection Failed"})