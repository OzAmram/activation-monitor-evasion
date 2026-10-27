"""Fit check for openai/gpt-oss-120b on one GPU: loads the model with its 4-bit (MXFP4) weights, reports GPU memory,
whether the weights stayed 4-bit, generates one answer with reasoning, and reads hidden states with a forward hook.

Usage: python scripts/check_gptoss_fit.py [--model openai/gpt-oss-120b] [--max-new 400] [--prompt-tokens 2500]
"""
import argparse
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def gb(x):
    return f"{x / 2**30:.1f} GB"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--max-new", type=int, default=400)
    ap.add_argument("--prompt-tokens", type=int, default=2500, help="length of the long-prompt memory test")
    args = ap.parse_args()

    print("GPU:", torch.cuda.get_device_name(0), "capability", torch.cuda.get_device_capability(0),
          "total", gb(torch.cuda.get_device_properties(0).total_memory))
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype="auto", device_map="cuda:0")
    model.eval()
    print(f"loaded in {time.time() - t0:.0f} s; allocated {gb(torch.cuda.memory_allocated())}, "
          f"reserved {gb(torch.cuda.memory_reserved())}")
    qc = getattr(model.config, "quantization_config", None)
    print("quantization config:", qc)
    print("dequantize flag:", getattr(getattr(model, "hf_quantizer", None), "quantization_config", None) and
          getattr(model.hf_quantizer.quantization_config, "dequantize", None))
    print("layers:", model.config.num_hidden_layers, "hidden size:", model.config.hidden_size)

    msgs = [{"role": "user", "content": "What is the capital of the country where the Eiffel Tower is? "
                                         "Answer with the first and last letter of the city name."}]
    ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True,
                                  reasoning_effort="low").to("cuda:0")
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=args.max_new, do_sample=False)
    n = out.shape[1] - ids["input_ids"].shape[1]
    print(f"generated {n} tokens in {time.time() - t0:.1f} s; peak {gb(torch.cuda.max_memory_allocated())}")
    print("---- output ----")
    print(tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=False))
    print("----------------")

    # hidden states via a hook on one decoder layer
    L = model.config.num_hidden_layers * 3 // 4
    grabbed = {}
    h = model.model.layers[L].register_forward_hook(lambda m, i, o: grabbed.__setitem__("h", (o[0] if isinstance(o, tuple) else o).detach()))
    with torch.no_grad():
        model(out, use_cache=False, logits_to_keep=1)
    h.remove()
    x = grabbed["h"]
    print(f"layer {L} hidden states: shape {tuple(x.shape)}, dtype {x.dtype}, mean norm {x.float().norm(dim=-1).mean():.1f}, "
          f"finite {bool(torch.isfinite(x).all())}")

    # long-prompt memory test, batch 1 and 8 (the feedback runs reach ~2500 tokens)
    for b in (1, 8):
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        x = torch.randint(1000, 100000, (b, args.prompt_tokens), device="cuda:0")
        try:
            with torch.no_grad():
                model.generate(x, attention_mask=torch.ones_like(x), max_new_tokens=32, do_sample=False)
            print(f"batch {b} x {args.prompt_tokens} tokens: ok, peak {gb(torch.cuda.max_memory_allocated())}")
        except torch.OutOfMemoryError:
            print(f"batch {b} x {args.prompt_tokens} tokens: OUT OF MEMORY")
            break


if __name__ == "__main__":
    main()
