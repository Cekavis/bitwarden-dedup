import json
import argparse
import copy
from typing import Dict, Any


def compute_hash(item: Dict[str, Any]) -> tuple:
    login = item.get("login") or {}
    username = login.get("username")
    password = login.get("password")
    return (item.get("name"), username, password)


def strip_non_essential_fields(item: Dict[str, Any]) -> Dict[str, Any]:
    obj = copy.deepcopy(item)
    for f in ["id", "revisionDate", "creationDate"]:
        obj.pop(f, None)

    if "login" in obj and isinstance(obj["login"], dict):
        login_obj = obj["login"]
        login_obj.pop("uris", None)
        if not login_obj:
            obj.pop("login")

    return obj


def main():
    parser = argparse.ArgumentParser(description="Bitwarden Export Deduplicator")
    parser.add_argument("input_file", help="Path to the Bitwarden JSON export file")
    parser.add_argument("output_file", help="Path to save the deduplicated JSON file")
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Preview mode: only show duplicates without saving",
    )
    args = parser.parse_args()

    try:
        with open(args.input_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading input file: {e}")
        return

    items = data.get("items", [])
    if not items:
        print("No items found in the export file.")
        return

    seen = {}
    duplicates = []
    unique_items = []

    for item in items:
        # 只对 type=1 (Login) 的类型进行去重处理
        if item.get("type") != 1:
            unique_items.append(item)
            continue

        h = compute_hash(item)
        if h in seen:
            uris_1 = seen[h].get("login", {}).get("uris", [])
            uris_2 = item.get("login", {}).get("uris", [])
            uris = set(uri.get("uri") for uri in uris_1) | set(
                uri.get("uri") for uri in uris_2
            )
            seen[h]["login"]["uris"] = [{"uri": uri} for uri in uris]
            duplicates.append((item, seen[h]))
        else:
            seen[h] = item
            unique_items.append(item)

    print(f"Total items: {len(items)}")
    print(f"Unique items: {len(unique_items)}")
    print(f"Duplicate items found: {len(duplicates)}")

    if args.preview:
        print("\n--- PREVIEW OF DUPLICATES ---")
        for i, (dup, orig) in enumerate(duplicates, 1):
            if strip_non_essential_fields(dup) != strip_non_essential_fields(orig):
                print(f"\n[Duplicate Pair {i}]")
                print("Original (Other fields):")
                print(json.dumps(orig, indent=2, ensure_ascii=False))
                print("Duplicate (Other fields):")
                print(json.dumps(dup, indent=2, ensure_ascii=False))
        print("\nPreview finished. Run without --preview to generate the output file.")
    else:
        data["items"] = unique_items
        try:
            with open(args.output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"\nDeduplicated file saved to {args.output_file}")
        except Exception as e:
            print(f"Error saving output file: {e}")


if __name__ == "__main__":
    main()
