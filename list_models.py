import tomllib
from openai import OpenAI

with open(".streamlit/secrets.toml", "rb") as file:
    key = tomllib.load(file)["SOCLAAS_API_KEY"]

client = OpenAI(base_url="https://soclaas-api.comp.nus.edu.sg/v1", api_key=key)
for model in client.models.list():
    print(model.id, getattr(model, "soclaas", ""))