import requests
import base64
from pathlib import Path

API_URL = "http://127.0.0.1:8045/v1/images/generations"
API_KEY = "sk-cd4398748b4945118d482d822c681fd1"

def generate_image(prompt, output_path="output.png"):
    """Tạo ảnh từ prompt"""
    print(f"Đang tạo ảnh: {prompt}")
    
    response = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "prompt": prompt,
            "n": 1,
            "size": "1024x1024"
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        if "data" in data and len(data["data"]) > 0:
            # Xử lý URL hoặc base64
            if "url" in data["data"][0]:
                img_data = requests.get(data["data"][0]["url"]).content
            elif "b64_json" in data["data"][0]:
                img_data = base64.b64decode(data["data"][0]["b64_json"])
            
            with open(output_path, 'wb') as f:
                f.write(img_data)
            print(f"✓ Đã lưu ảnh: {output_path}")
            return output_path
    
    print(f"✗ Lỗi: {response.text}")
    return None

if __name__ == "__main__":
    prompt = "A beautiful sunset over mountains, digital art"
    generate_image(prompt, "test_image.png")
