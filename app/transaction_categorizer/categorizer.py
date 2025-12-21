"""
Hybrid transaction categorization pipeline.

Flow: Transaction -> Rule Lookup -> [Match?] -> Return (confidence=1.0)
                                      | No match
                                 Gemma 3 270M Inference -> Top-2 logits -> Return prediction + confidence

Supports two inference backends:
  - PyTorch (default): Works on CUDA and Mac MPS
  - MLX (Mac-only): Lower RAM usage (~1GB). Requires:
      pip install mlx-lm
      python -m mlx_lm.convert --hf-path ./train/result/final -q --q-bits 4
"""

import os
import platform

_DIR = os.path.dirname(os.path.abspath(__file__))

LABELS = [
    "Coffee", "Restaurants", "Groceries", "Utilities", "Transit",
    "Subscriptions", "Shopping", "Travel", "Fees", "Other",
]

# Longer/more-specific keys must come before shorter ones so that e.g.
# "UBER EATS" matches Restaurants before "UBER" matches Transit.
RULES = {
    # Coffee
    "STARBUCKS": "Coffee",
    "PEETS COFFEE": "Coffee",
    "BLUE BOTTLE": "Coffee",
    "DUNKIN": "Coffee",
    "PHILZ COFFEE": "Coffee",
    # Restaurants & food delivery
    "UBER EATS": "Restaurants",
    "DOORDASH": "Restaurants",
    "GRUBHUB": "Restaurants",
    "POSTMATES": "Restaurants",
    "SEAMLESS": "Restaurants",
    "CAVIAR": "Restaurants",
    "MCDONALDS": "Restaurants",
    "CHIPOTLE": "Restaurants",
    "CHICK-FIL-A": "Restaurants",
    "SUBWAY": "Restaurants",
    # Groceries
    "WHOLE FOODS": "Groceries",
    "WHOLEFDS": "Groceries",
    "TRADER JOE": "Groceries",
    "SAFEWAY": "Groceries",
    "KROGER": "Groceries",
    "COSTCO": "Groceries",
    "INSTACART": "Groceries",
    "SPROUTS": "Groceries",
    "ALBERTSONS": "Groceries",
    "PUBLIX": "Groceries",
    # Transit
    "UBER": "Transit",
    "LYFT": "Transit",
    "SHELL": "Transit",
    "CHEVRON": "Transit",
    "EXXON": "Transit",
    "ARCO": "Transit",
    "SPEEDWAY": "Transit",
    "TEXACO": "Transit",
    "SUNOCO": "Transit",
    "FASTRAK": "Transit",
    "EZPASS": "Transit",
    "CALTRAIN": "Transit",
    "CLIPPER": "Transit",
    "BART": "Transit",
    # Utilities
    "PG&E": "Utilities",
    "COMCAST": "Utilities",
    "VERIZON": "Utilities",
    "SPECTRUM": "Utilities",
    "XFINITY": "Utilities",
    "T-MOBILE": "Utilities",
    "ATT*BILL": "Utilities",
    # Subscriptions
    "NETFLIX": "Subscriptions",
    "HULU": "Subscriptions",
    "DISNEY PLUS": "Subscriptions",
    "HBO MAX": "Subscriptions",
    "SPOTIFY": "Subscriptions",
    "APPLE MUSIC": "Subscriptions",
    "AMAZON PRIME": "Subscriptions",
    "PRIME VIDEO": "Subscriptions",
    "APPLE.COM/BILL": "Subscriptions",
    # Shopping
    "AMAZON": "Shopping",
    "WALMART": "Shopping",
    "TARGET": "Shopping",
    "BEST BUY": "Shopping",
    "HOME DEPOT": "Shopping",
    "LOWES": "Shopping",
    "IKEA": "Shopping",
    "MACYS": "Shopping",
    "NORDSTROM": "Shopping",
    # Travel
    "UNITED AIRLINES": "Travel",
    "DELTA AIR": "Travel",
    "AMERICAN AIRLINES": "Travel",
    "SOUTHWEST": "Travel",
    "JETBLUE": "Travel",
    "ALASKA AIRLINES": "Travel",
    "HILTON": "Travel",
    "MARRIOTT": "Travel",
    "HYATT": "Travel",
    "AIRBNB": "Travel",
    "BOOKING.COM": "Travel",
    "HERTZ": "Travel",
    "ENTERPRISE RENT": "Travel",
    "EXPEDIA": "Travel",
    # Fees
    "GEICO": "Fees",
    "TESLA INSURANCE": "Fees",
    "STATE FARM": "Fees",
    "PROGRESSIVE": "Fees",
    "ALLSTATE": "Fees",
    "GYMPASS": "Other",
    "PLANET FITNESS": "Other",
    # Other
    "VENMO": "Other",
    "PAYPAL": "Other",
    "ZELLE": "Other",
    "CASH APP": "Other",
}

BASE_MODEL = "google/gemma-3-270m-it"
ADAPTER_PATH = os.path.join(_DIR, "train", "result", "final")
MLX_MODEL_PATH = os.path.join(_DIR, "train", "result", "final-4bit")


# Trailing newline matches the triple-quoted LABEL_LIST in trainer.ipynb.
LABEL_LIST = "\n".join(f"- {label}" for label in LABELS) + "\n"


def _build_prompt(tx_text: str) -> str:
    return f"""You are a financial transaction categorization system.

Choose exactly ONE category from the list below.

Categories:
{LABEL_LIST}

Transaction:
{tx_text}

Answer with only the category name.
"""


def rule_lookup(tx_text: str) -> str | None:
    key = tx_text.lower()
    for k, v in RULES.items():
        if k.lower() in key:
            return v
    return None


# --- PyTorch inference ---

_torch_model = None
_torch_tokenizer = None


def _load_torch_model():
    global _torch_model, _torch_tokenizer
    if _torch_model is not None:
        return

    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    _torch_tokenizer = AutoTokenizer.from_pretrained(ADAPTER_PATH)

    if platform.system() == "Darwin":
        # float16 produces nan on MPS; float32 is fine for a 270M model.
        base = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL, dtype=torch.float32, device_map="mps"
        )
    else:
        base = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL, device_map="auto"
        )

    _torch_model = PeftModel.from_pretrained(base, ADAPTER_PATH)
    _torch_model.eval()


def _top2_predict(prompt: str):
    import torch
    import torch.nn.functional as F

    _load_torch_model()
    prompt_inputs = _torch_tokenizer(prompt, return_tensors="pt").to(_torch_model.device)
    prompt_len = prompt_inputs["input_ids"].shape[1]

    # Score each label by computing the average log-probability of its
    # full token sequence given the prompt as context.
    label_scores = []
    for label in LABELS:
        full_text = prompt + label
        inputs = _torch_tokenizer(full_text, return_tensors="pt").to(_torch_model.device)
        seq_len = inputs["input_ids"].shape[1]

        with torch.no_grad():
            logits = _torch_model(**inputs).logits[0]  # (seq_len, vocab_size)

        # logits[t] predicts the token at position t+1, so for label tokens
        # starting at prompt_len we read logits[prompt_len-1 .. seq_len-2].
        # Cast to float32 to avoid nan from float16 overflow in softmax.
        log_probs = F.log_softmax(logits.float(), dim=-1)
        score = 0.0
        n_tokens = seq_len - prompt_len
        for t in range(prompt_len, seq_len):
            token_id = inputs["input_ids"][0, t].item()
            score += log_probs[t - 1, token_id].item()

        if n_tokens > 0:
            score /= n_tokens

        label_scores.append((label, score))

    label_scores.sort(key=lambda x: x[1], reverse=True)
    top1 = label_scores[0]
    top2 = label_scores[1]
    confidence = top1[1] - top2[1]
    return top1, top2, confidence


# --- MLX inference (Mac-only, lower RAM) ---

_mlx_model = None
_mlx_tokenizer = None


def _load_mlx_model():
    global _mlx_model, _mlx_tokenizer
    if _mlx_model is not None:
        return

    from mlx_lm import load

    _mlx_model, _mlx_tokenizer = load(MLX_MODEL_PATH)


def _mlx_predict(prompt: str) -> str:
    from mlx_lm import generate

    _load_mlx_model()
    response = generate(_mlx_model, _mlx_tokenizer, prompt=prompt, max_tokens=20)

    for label in LABELS:
        if label.lower() in response.lower():
            return label
    return "Other"


# --- Public API ---


def categorize_transaction(
    tx_text: str, backend: str = "torch"
) -> tuple[str, float, str | None]:
    """Categorize a transaction using rules first, then model inference.

    Args:
        tx_text: Full transaction description text.
        backend: "torch" (default) or "mlx" (Mac-only, lower RAM).

    Returns:
        Tuple of (category, confidence, second_choice).
        Rules return confidence=1.0 and second_choice=None.
    """
    rule = rule_lookup(tx_text)
    if rule:
        return rule, 1.0, None

    prompt = _build_prompt(tx_text)

    if backend == "mlx":
        category = _mlx_predict(prompt)
        return category, 0.0, None

    top1, top2, confidence = _top2_predict(prompt)
    return top1[0], confidence, top2[0]


if __name__ == "__main__":
    test_cases = [
        "STARBUCKS #12345",
        "UNITED AIRLINES 0162398472",
        "OLIVE GARDEN #1234 CHICAGO IL",
        "SHELL OIL 57442098234 SF CA",
    ]
    for tx in test_cases:
        cat, conf, alt = categorize_transaction(tx, backend="torch")
        print(f"{tx} -> {cat} (confidence={conf:.2f}, alt={alt})")
