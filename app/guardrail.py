# Placeholder — Đồng (Vai C) sẽ implement logic guardrail
# Interface phải giữ nguyên để main.py không cần sửa

def check_input(query: str) -> tuple[bool, str]:
    """
    Returns (is_safe, reason).
    is_safe=True: cho phép qua, is_safe=False: chặn kèm reason.
    """
    # TODO: Đồng implement PII regex + injection heuristic
    return True, ""


def check_output(response: str) -> tuple[bool, str]:
    """
    Returns (is_safe, reason).
    """
    # TODO: Đồng implement output filtering
    return True, ""

