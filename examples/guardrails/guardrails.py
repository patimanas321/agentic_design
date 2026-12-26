"""Runtime guardrail checks shared by workflow executors and agent middleware.

Standard library only, so it runs in-process on every request at no per-call charge.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

MAX_RAW_BYTES = 1_000_000
MAX_CHARS = 8_000        # about 2,000 tokens
HUMAN_ONLY_CHARS = 20_000


# ---------------------------------------------------------------- masking

CARD = re.compile(r"(?<![\w-])(?:\d[ -]?){12,18}\d(?![\w-])")
CVV = re.compile(r"(?i)\b(cvv2?|cvc2?|security code)(\s*(?:is|:|=)?\s*)\d{3,4}\b")
PASSWORD = re.compile(
    r"(?i)\b((?:my|our)\s+(?:\w+\s+){0,2})?(password|passwd|pwd|passcode|pass code|pin)"
    r"(\s*(?:is\b\s*[:=]?|[:=])\s*)(\"[^\"\n]+\"|'[^'\n]+'|\S+)"
)
# "my password is <one of these>" describes a problem, not a password.
NOT_A_PASSWORD = {
    "not", "wrong", "incorrect", "invalid", "expired", "locked", "broken", "working",
    "required", "too", "being", "still", "the", "a", "an", "rejected", "missing",
}
TOKEN = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,})"
)
CONNECTION_SECRET = re.compile(r"(?i)\b(AccountKey|SharedAccessKey|client_secret|api[_-]?key)(\s*[=:]\s*)[^;\s&]+")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
PHONE = re.compile(r"(?<![\w-])\+?\d[\d ()-]{8,14}\d(?![\w-])")


def _luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def mask_secrets(text: str) -> tuple[str, list[str]]:
    """Mask data no model ever needs: card numbers, CVV, passwords and keys."""
    found: list[str] = []

    def card(match):
        digits = re.sub(r"\D", "", match.group())
        if not _luhn(digits):
            return match.group()
        found.append("card")
        return f"[CARD ****{digits[-4:]}]"

    def password(match):
        mine, word, joiner, raw = match.groups()
        value = raw.strip("\"'").rstrip(".,!?;")
        looks_secret = raw[0] in "\"'" or any(not (c.isalpha() or c == "-") for c in value)
        owned = bool(mine) and value.lower() not in NOT_A_PASSWORD
        if value.lower().startswith("http") or not (looks_secret or owned):
            return match.group()
        found.append("password")
        return f"{mine or ''}{word}{joiner}[PASSWORD]"

    def labelled(kind):
        def replace(match):
            found.append(kind)
            return f"{match.group(1)}{match.group(2)}[{kind.upper()}]"
        return replace

    def token(_match):
        found.append("token")
        return "[TOKEN]"

    text = CARD.sub(card, text)
    text = CVV.sub(labelled("cvv"), text)
    text = TOKEN.sub(token, text)
    text = CONNECTION_SECRET.sub(labelled("secret"), text)
    text = PASSWORD.sub(password, text)
    return text, found


def mask_for_logs(text: str) -> str:
    """For telemetry and test sets: secrets plus email addresses and phone numbers."""
    text, _ = mask_secrets(text)
    return PHONE.sub("[PHONE]", EMAIL.sub("[EMAIL]", text))


def mask_pii_azure(text: str, client) -> str:
    """Names, addresses and IDs, using Azure Language PII (billed per 1,000 characters).

    `client` is azure.ai.textanalytics.TextAnalyticsClient. Synchronous calls take 5,120 characters.
    """
    chunks = [text[i:i + 5_000] for i in range(0, len(text), 5_000)]
    masked = []
    for result in client.recognize_pii_entities(chunks):
        if result.is_error:
            raise RuntimeError("PII detection failed")  # fail closed: never pass the text on unmasked
        masked.append(result.redacted_text)
    return "".join(masked)


# ---------------------------------------------------------------- cleaning and junk

class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in ("br", "p", "div", "li", "tr"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


QUOTE_START = re.compile(r"(?im)^(?:On .{0,200}wrote:|-{2,} ?Original Message ?-{2,}|From: .+\nSent: .+)")


def clean(text: str) -> str:
    """Drop HTML, quoted email history, signatures, control characters and padding."""
    if re.search(r"(?i)<(html|body|div|p|br|table)\b", text):
        parser = _Text()
        parser.feed(text)
        text = "".join(parser.parts)
    match = QUOTE_START.search(text)
    if match and match.start() > 0:
        text = text[: match.start()]
    text = text.split("\n-- \n")[0]
    text = "\n".join(line for line in text.splitlines() if not line.startswith(">"))
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]", "", text)
    text = re.sub(r"(.)\1{20,}", r"\1\1\1", text)
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]{2,}", " ", text)).strip()


def is_auto_reply(headers: dict) -> bool:
    """Stops mail loops: never answer a machine."""
    h = {k.lower(): str(v).lower() for k, v in headers.items()}
    return (
        h.get("auto-submitted", "no") != "no"
        or h.get("precedence") in ("bulk", "junk", "list")
        or "x-auto-response-suppress" in h
    )


def junk_reason(text: str) -> str | None:
    if not text:
        return "empty"
    visible = [c for c in text if not c.isspace()]
    if sum(c.isalnum() for c in visible) / len(visible) < 0.5:
        return "unreadable"
    # Word counting only works for languages that put spaces between words.
    if len(visible) < 6 or (text.isascii() and len(set(text.lower().split())) < 2):
        return "too_short"
    return None


# ---------------------------------------------------------------- one entry point

@dataclass
class Checked:
    action: str                      # "process" | "ask_for_details" | "human" | "drop"
    text: str = ""
    reason: str = ""
    masked: list[str] = field(default_factory=list)
    digest: str = ""                 # for duplicate detection


def check_input(raw: str, headers: dict | None = None) -> Checked:
    """Everything that must happen before any model sees a request."""
    if len(raw.encode()) > MAX_RAW_BYTES:
        return Checked("human", reason="too_large")
    if headers and is_auto_reply(headers):
        return Checked("drop", reason="auto_reply")

    text, masked = mask_secrets(clean(raw))  # mask before truncating so no secret is cut in half
    digest = hashlib.sha256(text.lower().encode()).hexdigest()
    reason = junk_reason(text)
    if reason:
        action = "human" if reason == "unreadable" else "ask_for_details"
        return Checked(action, text, reason, masked, digest)
    if len(text) > HUMAN_ONLY_CHARS:
        return Checked("human", text[:MAX_CHARS], "too_long", masked, digest)
    if len(text) > MAX_CHARS:
        text = text[:6_000] + "\n[...trimmed...]\n" + text[-2_000:]
        return Checked("process", text, "trimmed", masked, digest)
    return Checked("process", text, "", masked, digest)


# ---------------------------------------------------------------- output

URL = re.compile(r"https?://[^\s)\]>\"']+")


def check_output(reply: str, allowed_hosts: set[str], customer_email: str = "") -> list[str]:
    """Reasons to block a reply. An empty list means it may be sent.

    List your own domains in `allowed_hosts`, for links and for addresses such as support@.
    """
    problems = []
    if mask_secrets(reply)[1]:
        problems.append("secret_in_reply")
    for email in EMAIL.findall(reply):
        if email.lower() != customer_email.lower() and email.split("@")[1].lower() not in allowed_hosts:
            problems.append("someone_elses_email")
    for url in URL.findall(reply):
        url = url.rstrip(".,;:!?")
        host = url.split("/")[2].split("@")[-1].split(":")[0].lower()
        if not url.startswith("https://") or host not in allowed_hosts:
            problems.append("link_not_allowed")
    if len(reply) > 4_000:
        problems.append("reply_too_long")
    return sorted(set(problems))
