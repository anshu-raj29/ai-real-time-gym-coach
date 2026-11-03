import logging
import re

from services.config.workout_config import PROMPT


logger = logging.getLogger(__name__)


def _safe_error_details(error):
    body = getattr(error, "body", None)
    provider_error = body.get("error", body) if isinstance(body, dict) else None
    code = getattr(error, "code", None)
    message = getattr(error, "message", None)
    response = getattr(error, "response", None)
    status = getattr(error, "status_code", None) or getattr(response, "status_code", "unavailable")

    if message is None and error.args and isinstance(error.args[0], str):
        message = error.args[0]

    if isinstance(provider_error, dict):
        code = provider_error.get("code") or code
        message = provider_error.get("message") or message
    elif isinstance(provider_error, str):
        message = provider_error or message

    def redact(value, limit):
        if value is None:
            return "unavailable"

        text = str(value)
        text = re.sub(r"(?i)(authorization\s*[:=]\s*)[^\r\n,;]+", r"\1[REDACTED]", text)
        text = re.sub(r"(?i)\bBearer\s+\S+", "Bearer [REDACTED]", text)
        text = re.sub(r"\b(?:gsk_|sk-)[A-Za-z0-9_-]+", "[REDACTED]", text)
        text = re.sub(
            r"(?i)(api[_ -]?key\s*[:=]\s*)[^\s,;]+",
            r"\1[REDACTED]",
            text,
        )
        return text[:limit]

    return (
        status,
        redact(code, 100),
        redact(message, 500),
    )


class LLMCoach:
    def __init__(self, groq_client):
        self.client = groq_client
        self.history = []
        self.system_prompt = PROMPT

    def give_feedback(self, event, issue):
        prompt = f"Event: {event}"

        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": prompt}
        ]

        model = "llama-3.1-8b-instant"
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.4,
            )
        except Exception as error:
            status, code, message = _safe_error_details(error)
            # Temporary diagnostics; remove after the deployed failure is identified.
            logger.warning(
                "Groq coaching request failed: model=%s exception_type=%s status=%s code=%s message=%s",
                model,
                type(error).__name__,
                status,
                code,
                message,
            )
            return "I can't provide coaching feedback right now. Keep your movements controlled and maintain good form."

        text = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": text})

        return text
    