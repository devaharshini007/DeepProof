import requests

url = "http://127.0.0.1:5000/analyze"
files = {'file': open(r"C:\Users\deva6\OneDrive\Desktop\DeepProof\backend\real1.jpg", 'rb')}

response = requests.post(url, files=files)
print(response.json())