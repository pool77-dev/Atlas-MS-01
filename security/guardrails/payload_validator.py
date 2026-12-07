import math
from typing import Any


class PayloadValidator:
    MAX_STRING_LENGTH = 4096
    MAX_KEY_LENGTH = 128
    MAX_DEPTH = 8
    MAX_ITEMS = 1000
    MAX_TOTAL_STRING_CHARS = 65536

    def validate(self, payload: Any) -> tuple[bool, str]:
        if payload is None:
            return True, "No payload"
        if not isinstance(payload, dict):
            return False, "Payload must be an object"

        state = {"items": 0, "chars": 0}
        valid, reason = self._validate_value(payload, depth=0, state=state)
        if not valid:
            return valid, reason
        return True, "Payload valid"

    def _validate_value(self, value, depth, state):
        state["items"] += 1
        if state["items"] > self.MAX_ITEMS:
            return False, "Payload contains too many items"
        if depth > self.MAX_DEPTH:
            return False, "Payload nesting exceeds maximum depth"

        if value is None or isinstance(value, bool):
            return True, "OK"

        if isinstance(value, str):
            if len(value) > self.MAX_STRING_LENGTH:
                return False, "Payload string too long"
            state["chars"] += len(value)
            if state["chars"] > self.MAX_TOTAL_STRING_CHARS:
                return False, "Payload text exceeds maximum size"
            return True, "OK"

        if isinstance(value, int):
            return True, "OK"

        if isinstance(value, float):
            if not math.isfinite(value):
                return False, "Non-finite numbers are not allowed"
            return True, "OK"

        if isinstance(value, list):
            for item in value:
                valid, reason = self._validate_value(item, depth + 1, state)
                if not valid:
                    return valid, reason
            return True, "OK"

        if isinstance(value, dict):
            for key, item in value.items():
                if not isinstance(key, str):
                    return False, "Payload keys must be strings"
                if len(key) > self.MAX_KEY_LENGTH:
                    return False, "Payload key too long"
                state["chars"] += len(key)
                if state["chars"] > self.MAX_TOTAL_STRING_CHARS:
                    return False, "Payload text exceeds maximum size"
                valid, reason = self._validate_value(item, depth + 1, state)
                if not valid:
                    return valid, reason
            return True, "OK"

        return False, f"Unsupported payload type: {type(value).__name__}"
