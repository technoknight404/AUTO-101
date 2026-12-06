"""Run a minimal generation request before enabling Phase 2 diagnosis."""

import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main():
    key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")
    if not key or not model:
        sys.exit("Model check pending. Set OPENAI_API_KEY and OPENAI_MODEL locally.")
    request = Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps({"model": model, "input": "Reply with OK."}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as error:
        sys.exit(f"Model check failed: HTTP {error.code}. Check model access and billing.")
    except (URLError, TimeoutError) as error:
        sys.exit(f"Model connection failed: {error}")
    if result.get("status") != "completed":
        sys.exit("Model request did not complete.")
    print(f"Generation completed with {model}.")


if __name__ == "__main__":
    main()
