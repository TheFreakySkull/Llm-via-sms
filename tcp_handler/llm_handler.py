import httpx
from textwrap import wrap 
from os import environ
from dotenv import load_dotenv

load_dotenv()

API_KEY = environ.get('API_KEY')
MODEL = environ.get('MODEL_NAME')
SYSTEM_PROMPT = environ.get('SYSTEM_PROMPT') 
URL = environ.get('URL')
HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}
async def send_to_llm(message, cache, name):
    
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": str(SYSTEM_PROMPT).format(name, cache)
            },
            {
                "role": "user",
                "content": message}
            ]
        }
    async with httpx.AsyncClient() as client:
        print(URL, payload, HEADERS, '\n')
        response = await client.post(str(URL), headers=HEADERS, json=payload, timeout=10000)
        try:
            data = response.json()['choices'][0]['message']['content']
            return data
        except (KeyError, IndexError):
            return f'Ошибка! {response.json()}'

