# Test Gemini qua Antigravity
import google.generativeai as genai

genai.configure(
    api_key="sk-cd4398748b4945118d482d822c681fd1",
    transport='rest',
    client_options={'api_endpoint': 'http://127.0.0.1:8045'}
)

model = genai.GenerativeModel('gemini-3-flash')
response = model.generate_content("Mô tả chi tiết hình ảnh: Một con mèo dễ thương đang ngồi trên bãi cỏ")
print(response.text)
