import os
import aiohttp
import json
from typing import AsyncGenerator
from dotenv import load_dotenv
load_dotenv()
async def stream_review(code: str, language: str) -> AsyncGenerator[str, None]:
    try:
        api_key = os.getenv("GROQ_API_KEY")        
        if not api_key:
            yield "Error: GROQ_API_KEY is not set."
            yield "##DONE##"
            return

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": f"You are an expert {language} code reviewer."},
                {"role": "user", "content": f"Review this {language} code:\n\n{code}"}
            ],
            "max_tokens": 1024,
            "temperature": 0,
            "stream": True
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=data) as response:
                print(f"DEBUG status: {response.status}")

                if response.status != 200:
                    error = await response.text()
                    print(f"DEBUG error body: {error}")
                    yield f"API Error {response.status}: {error}"
                    yield "##DONE##"
                    return

                async for raw_line in response.content:
                    line = raw_line.decode("utf-8").strip()
                    print(f"DEBUG raw line: {repr(line)}")  # see exactly what arrives

                    if not line or line == "data: [DONE]":
                        continue

                    if line.startswith("data: "):
                        line = line[6:]

                    try:
                        chunk = json.loads(line)
                        delta = chunk["choices"][0]["delta"].get("content", "")
                        if delta:
                            print(f"DEBUG delta: {repr(delta)}")
                            yield delta
                    except json.JSONDecodeError as e:
                        print(f"DEBUG json error: {e} on line: {repr(line)}")
                        continue

        yield "##DONE##"

    except Exception as e:
        print(f"DEBUG exception: {str(e)}")
        yield f"Error: {str(e)}"
        yield "##DONE##"