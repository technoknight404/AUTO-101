"""Repeat the local model evaluation and save individual results as JSON."""

import argparse
import json
from pathlib import Path
from random import Random

import numpy as np
import onnxruntime as ort
from huggingface_hub import snapshot_download
from tokenizers import Tokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("rounds must be positive")
    samples = Path(__file__).parent / "public" / "samples"
    labels = json.loads((samples / "labels.json").read_text())
    folder = Path(snapshot_download("HuggingFaceTB/SmolLM2-135M-Instruct",
                  revision="12fd25f77366fa6b3b4b768ec3050bf629380bac",
                  allow_patterns=["onnx/model_int8.onnx", "tokenizer.json"], token=False))
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(str(folder / "onnx/model_int8.onnx"), options,
                                 providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    letters = "ABCD"
    letter_ids = [tokenizer.token_to_id(letter) for letter in letters]
    cache = {item.name: np.zeros((1, item.shape[1], 0, item.shape[3]), np.float32)
             for item in model.get_inputs() if item.name.startswith("past_key_values.")}
    results = []
    for round_number in range(args.rounds):
        for index, (key, expected) in enumerate(labels.items()):
            log = (samples / f"{key}.txt").read_text()
            rng = Random(101 + index)
            choices = rng.sample([label for label in labels.values() if label != expected], 3)
            choices.insert((index + round_number) % 4, expected)
            menu = "\n".join(f"{letter}. {label}" for letter, label in zip(letters, choices))
            prompt = (f"<|im_start|>user\nWhich label best describes these logs?\n{log}"
                      f"\n{menu}\nAnswer with a single letter.<|im_end|>\n<|im_start|>assistant\n")
            sequence = np.array([tokenizer.encode(prompt).ids], dtype=np.int64)
            feeds = dict(cache, input_ids=sequence, attention_mask=np.ones_like(sequence))
            if any(item.name == "position_ids" for item in model.get_inputs()):
                feeds["position_ids"] = np.arange(sequence.size, dtype=np.int64)[None, :]
            logits, = model.run(["logits"], feeds)
            predicted = choices[int(logits[0, -1, letter_ids].argmax())]
            results.append(dict(round=round_number + 1, sample=key, expected=expected,
                                predicted=predicted, correct=predicted == expected, choices=choices))
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"{sum(r['correct'] for r in results)}/{len(results)} correct")
    print("First mismatch:", next((r for r in results if not r["correct"]), None))


if __name__ == "__main__":
    main()
