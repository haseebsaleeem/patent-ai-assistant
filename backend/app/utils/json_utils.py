import numpy as np


def json_safe_default(obj):
    """Fallback encoder for json.dumps — converts any leftover numpy/pandas
    scalar types to native Python types. A safety net in addition to the
    explicit casting in patent_service.py, in case a future column reintroduces this."""
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.bool_):
        return bool(obj)
    raise TypeError(
        f"Object of type {type(obj).__name__} is not JSON serializable")
