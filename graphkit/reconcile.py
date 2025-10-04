from typing import Any, Tuple

def reconcile_values(primary: Any, secondary: Any, tol: float=1e-6) -> Tuple[Any, bool]:
    # Return (value, is_degraded). If abs diff > tol, mark degraded.
    try:
        diff = abs(primary - secondary)
    except Exception:
        diff = 1e9
    if diff <= tol:
        return primary, False
    # choose primary but mark degraded
    return primary, True
