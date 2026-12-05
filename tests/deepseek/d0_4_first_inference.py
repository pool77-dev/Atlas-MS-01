import os
import time
from datetime import datetime, timezone

import requests


API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-flash"

# Precios DeepSeek V4.1 Flash por 1M tokens.
# Revisar periódicamente según la documentación oficial.
PRICES = {
    "off_peak": {
        "cache_hit": 0.003,
        "cache_miss": 0.15,
        "output": 0.60,
    },
    "peak": {
        "cache_hit": 0.006,
        "cache_miss": 0.30,
        "output": 1.20,
    },
}


def is_peak_time(dt):
    """
    DeepSeek:
    Peak hours: 01:00-04:00 y 06:00-10:00 UTC,
    lunes a viernes.
    """
    weekday = dt.weekday()
    hour = dt.hour

    return (
        weekday < 5
        and (
            1 <= hour < 4
            or 6 <= hour < 10
        )
    )


prompt = "Explica en una frase qué es una estafa de suplantación de identidad."

api_key = os.environ.get("DEEPSEEK_API_KEY")

if not api_key:
    raise RuntimeError(
        "DEEPSEEK_API_KEY no está disponible en el entorno."
    )


payload = {
    "model": MODEL,
    "messages": [
        {
            "role": "user",
            "content": prompt,
        }
    ],
    "stream": False,
}


headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
}


request_time = datetime.now(timezone.utc)

start = time.perf_counter()

response = requests.post(
    API_URL,
    headers=headers,
    json=payload,
    timeout=120,
)

latency = time.perf_counter() - start


print("=" * 60)
print("ATLAS — D0.4 DEEPSEEK FIRST INFERENCE")
print("=" * 60)

print(f"HTTP status: {response.status_code}")
print(f"Latency: {latency:.3f} seconds")
print(f"UTC request time: {request_time.isoformat()}")

print()
print("RAW RESPONSE:")
print(response.text)

print()
print("=" * 60)


if response.ok:

    data = response.json()
    usage = data.get("usage", {})

    prompt_tokens = usage.get("prompt_tokens", 0)
    completion_tokens = usage.get("completion_tokens", 0)
    total_tokens = usage.get("total_tokens", 0)

    prompt_details = usage.get(
        "prompt_tokens_details",
        {}
    )

    completion_details = usage.get(
        "completion_tokens_details",
        {}
    )

    cache_hit_tokens = usage.get(
        "prompt_cache_hit_tokens",
        prompt_details.get("cached_tokens", 0)
    )

    cache_miss_tokens = usage.get(
        "prompt_cache_miss_tokens",
        prompt_tokens - cache_hit_tokens
    )

    reasoning_tokens = usage.get(
        "reasoning_tokens",
        completion_details.get("reasoning_tokens", 0)
    )

    pricing_period = (
        "peak"
        if is_peak_time(request_time)
        else "off_peak"
    )

    prices = PRICES[pricing_period]

    input_cache_hit_cost = (
        cache_hit_tokens / 1_000_000
    ) * prices["cache_hit"]

    input_cache_miss_cost = (
        cache_miss_tokens / 1_000_000
    ) * prices["cache_miss"]

    output_cost = (
        completion_tokens / 1_000_000
    ) * prices["output"]

    total_cost = (
        input_cache_hit_cost
        + input_cache_miss_cost
        + output_cost
    )

    print("REGISTERED DATA")
    print("=" * 60)

    print(f"provider: deepseek")
    print(f"model: {data.get('model', MODEL)}")
    print(f"latency_seconds: {latency:.3f}")

    print()
    print("TOKENS")

    print(f"input_tokens: {prompt_tokens}")
    print(f"input_cache_hit_tokens: {cache_hit_tokens}")
    print(f"input_cache_miss_tokens: {cache_miss_tokens}")
    print(f"output_tokens: {completion_tokens}")
    print(f"reasoning_tokens: {reasoning_tokens}")
    print(f"total_tokens: {total_tokens}")

    print()
    print("PRICING")

    print(f"pricing_period: {pricing_period}")
    print(
        f"input_cache_hit_price_per_million: "
        f"${prices['cache_hit']}"
    )
    print(
        f"input_cache_miss_price_per_million: "
        f"${prices['cache_miss']}"
    )
    print(
        f"output_price_per_million: "
        f"${prices['output']}"
    )

    print()
    print("COST")

    print(
        f"input_cache_hit_cost_usd: "
        f"${input_cache_hit_cost:.8f}"
    )
    print(
        f"input_cache_miss_cost_usd: "
        f"${input_cache_miss_cost:.8f}"
    )
    print(
        f"output_cost_usd: "
        f"${output_cost:.8f}"
    )
    print(
        f"total_cost_usd: "
        f"${total_cost:.8f}"
    )

    choices = data.get("choices", [])

    if choices:
        message = choices[0].get("message", {})

        print()
        print("RESPONSE")
        print(message.get("content"))

else:
    print("DeepSeek request failed.")
