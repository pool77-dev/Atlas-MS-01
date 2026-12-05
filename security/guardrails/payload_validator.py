from typing import Any


class PayloadValidator:

    MAX_STRING_LENGTH = 4096

    def validate(self, payload: Any) -> tuple[bool, str]:

        if payload is None:
            return True, "No payload"

        if not isinstance(payload, dict):
            return False, "Payload must be an object"

        for key, value in payload.items():

            if not isinstance(key, str):
                return False, "Payload keys must be strings"

            if len(key) > 128:
                return False, "Payload key too long"

            if isinstance(value, str):
                if len(value) > self.MAX_STRING_LENGTH:
                    return False, f"Payload field '{key}' too long"

            elif isinstance(value, (dict, list, int, float, bool)) or value is None:
                continue

            else:
                return False, f"Unsupported payload type for '{key}'"

        return True, "Payload valid"
