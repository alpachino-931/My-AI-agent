import os
from pathlib import Path

from dotenv import load_dotenv
from gigachat import GigaChat

ROOT = Path(__file__).resolve().parent
CERT_PATH = ROOT / "15 Ошибки и Pydantic" / "certs" / "russian_trusted_root_ca_pem (1).crt"

load_dotenv(ROOT / ".env")

try:
    with GigaChat(
        credentials=os.getenv("GIGACHAT_CREDENTIALS"),
        scope=os.getenv("GIGACHAT_SCOPE"),
        ca_bundle_file=str(CERT_PATH),
    ) as client:
        for model in client.get_models().data:
            print(model.id_)
except Exception as error:
    print("Ошибка:", type(error).__name__, str(error)[:200])
