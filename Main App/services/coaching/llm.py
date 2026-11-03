import logging
import re

from services.config.workout_config import PROMPT


logger = logging.getLogger(__name__)

_CHAT_MODEL_PREFERENCE = (
    "openai/gpt-oss-20b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "openai/gpt-oss-120b",
)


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
        self.model = None
        self._model_lookup_failed = False

    def _get_chat_model(self):
        if self.model:
            return self.model

        if self._model_lookup_failed:
            raise RuntimeError("No active supported Groq chat model is available to this API key.")

        models = self.client.models.list()
        available = {
            model.id
            for model in models.data
            if getattr(model, "active", True) is not False
        }

        for model_id in _CHAT_MODEL_PREFERENCE:
            if model_id in available:
                self.model = model_id
                logger.info("Selected Groq chat model from authenticated model list: %s", model_id)
                return model_id

        self._model_lookup_failed = True
        raise RuntimeError("No active supported Groq chat model is available to this API key.")

    def give_feedback(self, event, issue):
        prompt = f"Event: {event}"

        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": prompt}
        ]

        model = "unresolved"
        try:
            model = self._get_chat_model()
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
    