import base64
import logging
import re
from anthropic import Anthropic
from config import ANTHROPIC_API_KEY

logger = logging.getLogger(__name__)

class AIOCRProcessor:
    def __init__(self):
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None
    
    def encode_image(self, image_path):
        """Encode image to base64 for API"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"Failed to encode image {image_path}: {e}")
            return None
    
    def extract_offer_data(self, image_path, provider_name, source_type):
        """Extract structured offer data from screenshot using Anthropic Claude"""
        if not self.client:
            logger.error("Anthropic client not initialized - API key missing")
            return None
        
        try:
            base64_image = self.encode_image(image_path)
            if not base64_image:
                return None
            
            prompt = f"""
            Analyze this screenshot from {provider_name}'s {source_type} and extract any deals, offers, or promotions.
            
            Look for:
            1. Offer provider (company name)
            2. Coupon codes or promo codes
            3. Offer type (discount, bonus, cashback, free shipping, etc.)
            4. Offer value (percentage, dollar amount, or other value)
            
            Return the data in this exact JSON format:
            {{
                "provider": "company name",
                "coupon_code": "code if found",
                "type": "offer type",
                "value": "offer value",
                "confidence": "high/medium/low"
            }}
            
            If no offer is found, return:
            {{
                "provider": null,
                "coupon_code": null,
                "type": null,
                "value": null,
                "confidence": "none"
            }}
            """
            
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                temperature=0.1,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": base64_image
                                }
                            }
                        ]
                    }
                ]
            )
            
            # Extract JSON from response
            content = message.content[0].text
            json_data = self.extract_json_from_response(content)
            
            if json_data:
                logger.info(f"Successfully extracted offer data from {image_path}")
                return json_data
            else:
                logger.warning(f"No valid JSON found in AI response for {image_path}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to extract offer data from {image_path}: {e}")
            return None
    
    def extract_json_from_response(self, content):
        """Extract JSON from AI response"""
        try:
            # Find JSON pattern in response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                import json
                json_str = json_match.group()
                return json.loads(json_str)
            return None
        except Exception as e:
            logger.error(f"Failed to parse JSON from response: {e}")
            return None
    
    def validate_offer_data(self, data):
        """Validate extracted offer data"""
        if not data:
            return False
        
        required_fields = ['provider', 'coupon_code', 'type', 'value', 'confidence']
        
        # Check if all required fields exist
        for field in required_fields:
            if field not in data:
                return False
        
        # Check if at least some offer data is present
        if data['confidence'] == 'none':
            return False
        
        return True
