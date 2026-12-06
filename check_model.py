"""Run a minimal generation request before enabling Phase 2 diagnosis."""

import json
import os
import sys
from secrets import token_hex
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main():
    gateway_key = os.getenv("AI_GATEWAY_API_KEY") or os.getenv("VERCEL_OIDC_TOKEN")
    key = gateway_key or os.getenv("OPENAI_API_KEY")
    model = (
        os.getenv("AI_GATEWAY_MODEL", "google/gemini-2.5-flash-lite")
        if gateway_key else os.getenv("OPENAI_MODEL")
    )
    if not key or not model:
        sys.exit("Model check pending. Set OPENAI_API_KEY and OPENAI_MODEL locally.")
    challenge = "READY-" + token_hex(4)
    endpoint = "https://ai-gateway.vercel.sh" if gateway_key else "https://api.openai.com"
    request = Request(
        endpoint + "/v1/chat/completions",
        data=json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": "Reply with exactly " + challenge}],
        }).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as error:
        sys.exit(f"Model check failed: HTTP {error.code}. Check model access and billing.")
    except (URLError, TimeoutError) as error:
        sys.exit(f"Model connection failed: {error}")
    replies = result.get("choices") or []
    if not replies or (replies[0].get("message", {}).get("content") or "").strip() != challenge:
        sys.exit("Model response did not match the requested challenge.")
    print(f"{model} returned the requested challenge: {challenge}")


if __name__ == "__main__":
    main()
