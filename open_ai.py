from openai import OpenAI
from os import getenv
from dotenv import load_dotenv

load_dotenv()
api_token = getenv("OPENAI_API")

client = OpenAI(api_key=api_token)

def main(prompt):
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    return [img.url for img in response.data]



