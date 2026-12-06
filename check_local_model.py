"""Generate a short reply with the same pinned CPU model on every run."""

from pathlib import Path

import numpy as np
import onnxruntime as ort
from huggingface_hub import snapshot_download
from tokenizers import Tokenizer


def main():
    repo = "HuggingFaceTB/SmolLM2-135M-Instruct"
    folder = Path(snapshot_download(
        repo, revision="12fd25f77366fa6b3b4b768ec3050bf629380bac",
        allow_patterns=["tokenizer.json", "onnx/model_int8.onnx"], token=False,
    ))
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(str(folder / "onnx/model_int8.onnx"), options,
                                 providers=["CPUExecutionProvider"])
    prompt = "<|im_start|>user\nWhat is the capital of France?<|im_end|>\n<|im_start|>assistant\n"
    tokens = tokenizer.encode(prompt, add_special_tokens=False).ids
    generated = []
    # This bounded smoke test evaluates the full short sequence at each step.
    empty_cache = {
        item.name: np.zeros((1, item.shape[1], 0, item.shape[3]), np.float32)
        for item in model.get_inputs() if item.name.startswith("past_key_values.")
    }
    for _ in range(12):
        sequence = np.array([tokens + generated], dtype=np.int64)
        feeds = dict(empty_cache, input_ids=sequence, attention_mask=np.ones_like(sequence))
        if any(item.name == "position_ids" for item in model.get_inputs()):
            feeds["position_ids"] = np.arange(sequence.size, dtype=np.int64)[None, :]
        logits, = model.run(["logits"], feeds)
        next_token = int(logits[0, -1].argmax())
        if next_token == tokenizer.token_to_id("<|im_end|>"):
            break
        generated.append(next_token)
    reply = tokenizer.decode(generated).strip()
    if "paris" not in reply.casefold():
        raise SystemExit(f"Unexpected answer to the local inference probe: {reply!r}")
    print(f"{repo} generated {len(generated)} tokens: {reply!r}")


if __name__ == "__main__":
    main()
