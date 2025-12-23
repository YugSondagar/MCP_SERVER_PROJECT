import trafilatura
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def clean_html_to_txt(html: str):
    try:
        extracted = trafilatura.extract(
        html,
        include_tables=False,
        output_format="txt",
    )
        return extracted
    except Exception:
        return None
    
def get_response_from_llm(user_prompt,system_prompt,model):
    api_key = os.getenv("GROQ_API_KEY")

    groq_client = Groq(api_key=api_key)
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":user_prompt},
        ],
        model=model
    )
    return chat_completion.choices[0].message.content