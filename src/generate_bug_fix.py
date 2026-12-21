import argparse
import json
import os
import re
from pathlib import Path
from urllib import request


def apply_ui_13_z_index(repo_root: Path, target_file: str) -> bool:
    file_path = repo_root / (target_file or "src/App.css")
    if not file_path.exists():
        return False

    content = file_path.read_text(encoding="utf-8")
    marker = "/* UI-13 modal/navbar z-index fix */"
    if marker in content:
        return True

    patch = (
        f"\n{marker}\n"
        ".modal-backdrop { z-index: 1040; }\n"
        ".modal { z-index: 1050; }\n"
        "header, .navbar { z-index: 1020; }\n"
    )
    file_path.write_text(content + patch, encoding="utf-8")
    return True


def apply_ui_14_drawer_overflow(repo_root: Path, target_file: str) -> bool:
    file_path = repo_root / (target_file or "src/App.css")
    if not file_path.exists():
        return False

    content = file_path.read_text(encoding="utf-8")
    marker = "/* UI-14 cart drawer overflow fix */"
    if marker in content:
        return True

    patch = (
        f"\n{marker}\n"
        ".cart-drawer, .cart-sidebar {\n"
        "  max-width: 100%;\n"
        "  box-sizing: border-box;\n"
        "  overflow-x: hidden;\n"
        "}\n"
    )
    file_path.write_text(content + patch, encoding="utf-8")
    return True


def apply_ui_15_cart_guard(repo_root: Path, target_file: str) -> bool:
    file_path = repo_root / (target_file or "src/components/cart/Cart.js")
    if not file_path.exists():
        return False

    content = file_path.read_text(encoding="utf-8")
    if "isCartEmpty" in content and "disabled={isCartEmpty}" in content:
        return True

    guard_snippet = (
        "const totalQty = (cartItems || []).reduce("
        "(sum, item) => sum + (Number(item.quantity) || 0), 0);\n"
        "  const isCartEmpty = !cartItems || cartItems.length === 0 || totalQty <= 0;\n"
    )

    updated = re.sub(
        r"<button([^>]*id=[\"']checkout_btn[\"'][^>]*)>",
        r"<button\1 disabled={isCartEmpty} aria-disabled={isCartEmpty}>",
        content,
        count=1,
    )
    if updated == content:
        return False

    if "return (" in updated:
        updated = updated.replace("return (", guard_snippet + "  return (", 1)

    file_path.write_text(updated, encoding="utf-8")
    return True


def generate_llm_patch(repo_root: Path, target: dict) -> bool:
    api_key = os.getenv("OPENAI_API_KEY")
    rel_file = target.get("file", "")
    file_path = repo_root / rel_file
    if not api_key or not rel_file or not file_path.exists():
        return False

    original = file_path.read_text(encoding="utf-8")
    prompt = (
        "Return ONLY the full updated file content (no markdown fences). "
        "Make minimal, targeted changes to fix the bug.\n"
        f"Bug ID: {target.get('bugId')}\n"
        f"Category: {target.get('category', '')}\n"
        f"Problem: {target.get('problemStatement', '')}\n"
        f"File: {rel_file}\n\n"
        f"{original[:12000]}"
    )

    body = json.dumps({
        "model": os.getenv("OPENAI_PATCH_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")

    req = request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    patched = data["choices"][0]["message"]["content"].strip()
    if patched.startswith("```"):
        patched = re.sub(r"^```[a-zA-Z0-9_-]*\n|\n```$", "", patched).strip()

    # Basic sanity guard against empty or severely truncated responses
    if not patched or len(patched) < len(original) * 0.5:
        return False

    file_path.write_text(patched + "\n", encoding="utf-8")
    return True


PATCH_HANDLERS = {
    "UI-13": apply_ui_13_z_index,
    "UI-14": apply_ui_14_drawer_overflow,
    "UI-15": apply_ui_15_cart_guard,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-file", required=True, help="Path to single-target JSON")
    parser.add_argument("--repo-root", default=".", help="Repository root path")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    target = json.loads(Path(args.target_file).read_text(encoding="utf-8"))

    bug_id = target.get("bugId", "")
    target_file = target.get("file", "")
    handler = PATCH_HANDLERS.get(bug_id)

    applied = handler(repo_root, target_file) if handler else False
    if not applied:
        applied = generate_llm_patch(repo_root, target)

    print(f"{bug_id}: applied={applied} file={target_file}")
    return 0 if applied else 1


if __name__ == "__main__":
    raise SystemExit(main())
