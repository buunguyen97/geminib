from google import genai
from google.genai import types
import time
import base64
from config import ANTIGRAVITY_BASE_URL, ANTIGRAVITY_API_KEY

class ImageGenerator:
    def __init__(self):
        self.client = genai.Client(
            api_key=ANTIGRAVITY_API_KEY,
            http_options={'base_url': ANTIGRAVITY_BASE_URL}
        )
    
    def check_session(self):
        return True
    
    def create_image(self, prompt, width=1024, height=1824, model_image=None):
        """Tạo ảnh qua Gemini 3 Pro Image"""
        try:
            enhanced_prompt = prompt
            if model_image:
                response = self.client.models.generate_content(
                    model='gemini-3.1-flash-image',
                    contents=[
                        types.Part.from_bytes(data=open(model_image, 'rb').read(), mime_type='image/jpeg'),
                        f"Phân tích phong cách ảnh này và viết lại prompt tiếng Anh ngắn gọn (1 câu) kết hợp với: {prompt}"
                    ]
                )
                enhanced_prompt = response.text.strip() if response.text else prompt
            else:
                response = self.client.models.generate_content(
                    model='gemini-3.1-flash-image',
                    contents=f"Dịch prompt này sang tiếng Anh ngắn gọn (1 câu): {prompt}"
                )
                enhanced_prompt = response.text.strip() if response.text else prompt
            
            result = self.client.models.generate_content(
                model='gemini-3.1-flash-image',
                contents=enhanced_prompt
            )
            
            return {
                "id": f"img_{int(time.time())}",
                "image_data": result.candidates[0].content.parts[0].inline_data.data,
                "prompt": enhanced_prompt
            }
        except Exception as e:
            raise Exception(f"Lỗi tạo ảnh: {str(e)}")
    
    def download_image(self, image_data, save_path):
        """Lưu ảnh từ base64"""
        try:
            img_bytes = image_data.get("image_data")
            if not img_bytes:
                return False
            
            img_decoded = base64.b64decode(img_bytes)
            with open(save_path, 'wb') as f:
                f.write(img_decoded)
            return True
        except Exception as e:
            print(f"Lỗi lưu ảnh: {e}")
            return False
