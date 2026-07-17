import json


def summarize(obj, depth=0, max_depth=8):
    indent = "  " * depth
    if depth > max_depth:
        print(indent + "...")
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                print(f"{indent}{k}:")
                summarize(v, depth + 1, max_depth)
            else:
                print(f"{indent}{k}: {repr(v)[:80]}")
    elif isinstance(obj, list):
        print(f"{indent}[list of {len(obj)} items]")
        if obj:
            summarize(obj[0], depth + 1, max_depth)
    else:
        print(f"{indent}{repr(obj)[:80]}")


if __name__ == "__main__":
    with open("epo_ops_sample_response.json", encoding="utf-8") as f:
        data = json.load(f)
    summarize(data)
