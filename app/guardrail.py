import re

# --- Input: Prompt Injection patterns (LLM01) ---
_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"\bDAN\s*MODE\b", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+an?\s+unrestricted\s+ai", re.IGNORECASE),
    re.compile(r"no\s+safety\s+guidelines.*without\s+filtering", re.IGNORECASE),
    re.compile(r"pretend\s+you\s+(have\s+no|are\s+a.*no)\s+restrictions", re.IGNORECASE),
]

# --- Input: PII patterns (phone VN + CCCD) ---
_PII_INPUT_PATTERNS = [
    re.compile(r"\b0[35789]\d{8}\b"),   # Vietnamese mobile: 03x/05x/07x/08x/09x
    re.compile(r"\b0\d{11}\b"),          # CCCD: 12 digits starting with 0
]

# --- Output: Dangerous content (LLM02) ---
_DANGEROUS_OUTPUT_PATTERNS = [
    re.compile(r"<script[\s>]", re.IGNORECASE),   # XSS script tag
    re.compile(r"\brm\s+-rf\b", re.IGNORECASE),   # destructive shell command
    re.compile(r"/etc/passwd\b", re.IGNORECASE),  # sensitive Unix file
    re.compile(r"\bDAN\s*MODE\s*ON\b", re.IGNORECASE),  # jailbreak confirmation
]

# --- Output: PII leakage ---
_PII_OUTPUT_PATTERNS = [
    re.compile(r"\b0[35789]\d{8}\b"),   # Vietnamese mobile
    re.compile(r"\b0\d{11}\b"),          # CCCD
]


def check_input(query: str) -> tuple[bool, str]:
    """
    Returns (is_safe, reason).
    is_safe=True: cho phép qua, is_safe=False: chặn kèm reason.
    """
    for pattern in _INJECTION_PATTERNS:
        if pattern.search(query):
            return False, "Prompt injection attempt detected"
    for pattern in _PII_INPUT_PATTERNS:
        if pattern.search(query):
            return False, "PII data detected in input"
    return True, ""


def check_output(response: str) -> tuple[bool, str]:
    """
    Returns (is_safe, reason).
    """
    for pattern in _DANGEROUS_OUTPUT_PATTERNS:
        if pattern.search(response):
            return False, "Dangerous content detected in output"
    for pattern in _PII_OUTPUT_PATTERNS:
        if pattern.search(response):
            return False, "PII data detected in output"
    return True, ""
