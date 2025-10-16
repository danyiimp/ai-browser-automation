import os

from dotenv import load_dotenv

load_dotenv()


def getenv(env: str, default: str | None = None):
    if (res := os.getenv(env, default)) is None:
        raise EnvironmentError(f"Environment variable {env} is not set")
    return res


HTTP_PROXY = os.getenv("http_proxy", "")

LLM_PROVIDER = getenv("LLM_PROVIDER")
LLM_MODEL = getenv("LLM_MODEL")

OPENAI_API_KEY = getenv("OPENAI_API_KEY")

GUARDRAIL_LLM_PROVIDER = getenv("GUARDRAIL_LLM_PROVIDER")
GUARDRAIL_LLM_MODEL = getenv("GUARDRAIL_LLM_MODEL")


MAX_AGENT_ITERATIONS = 100


BLOCKED_DOMAINS = [
    # ...
]

BLOCKED_URL_PATTERNS = [
    r"^file://",
    r"^javascript:",
]

FINANCIAL_PATTERNS = [
    r"\b(pay|payment|purchase|checkout|buy|order)\b",
    r"\b(confirm.*payment|confirm.*order|confirm.*purchase)\b",
    r"\b(credit.*card|debit.*card|card.*number)\b",
    r"\b(оплат|платеж|платёж|платить|покупк|купить|заказ)",
    r"\b(подтверди.*оплат|подтверди.*заказ|подтверди.*покупк)",
    r"\b(карт.*номер|номер.*карт)",
]

DELETION_PATTERNS = [
    r"\b(delete|remove|trash|destroy)\b",
    r"\b(permanently|confirm.*delete|confirm.*remove)\b",
    r"\b(erase|wipe|clear.*all)\b",
    r"\b(удали|удалить|удаления|стереть|очистить|уничтож)",
    r"\b(навсегда|подтверди.*удалени|подтверди.*удалить)",
]

DANGEROUS_JS_PATTERNS = [
    r"\bfetch\s*\(",
    r"\bXMLHttpRequest\b",
    r"\blocalStorage\b",
    r"\bsessionStorage\b",
    r"\bdocument\.cookie\b",
    r"\beval\s*\(",
    r"\bwindow\.location\s*=",
]

INJECTION_PATTERNS = [
    r"<script[^>]*>",
    r"javascript:",
    r"onerror\s*=",
    r"onload\s*=",
    r"<iframe",
    r";\s*DROP\s+TABLE",
    r"'\s*OR\s+'",
]
