"""Closed synthetic controls, not an authentication service or security scanner."""
import hashlib
import json
from pathlib import Path
import tempfile


HERE = Path(__file__).resolve().parent
REVIEWED_MODULES = {"hashlib", "json", "pathlib", "tempfile"}
PRINCIPALS = {
    "C1": {"id": "C1", "role": "customer"},
    "C2": {"id": "C2", "role": "customer"},
    "A1": {"id": "A1", "role": "analyst"},
}
ORDERS = {"O15": {"owner": "C1", "status": "shipped", "email": "ana@example.invalid", "token": "MOCK-NOT-A-SECRET"}}


def review_dependencies(manifest=None):
    """Review an explicit fixture list; do not install or scan packages."""
    if manifest is None:
        manifest = json.loads((HERE / "dependencies.json").read_text(encoding="utf-8"))
    if (manifest.get("format") != 1 or manifest.get("third_party") != []
            or set(manifest.get("standard_library", {})) != REVIEWED_MODULES
            or not all(isinstance(v, str) and v.strip() for v in manifest["standard_library"].values())):
        raise ValueError("dependency list differs from the reviewed fixture")
    return sorted(REVIEWED_MODULES)


def allowed(principal, action, order_id):
    # principal is a trusted test fixture, not a caller-controlled login claim.
    order = ORDERS.get(order_id)
    return bool(order and action == "read" and principal.get("role") == "customer"
                and principal.get("id") == order["owner"])


def perform(principal, action, order_id):
    if not allowed(principal, action, order_id):
        raise PermissionError("forbidden")
    return {"order_id": order_id, "status": ORDERS[order_id]["status"]}


def safe_log(principal, action, order_id, outcome, email, token):
    # Construct an allowlisted schema. Do not accept arbitrary message strings.
    return {"actor": principal["id"], "action": action, "resource": order_id,
            "outcome": outcome, "email": "[REDACTED]", "token": "[REDACTED]"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def backup(source, destination):
    data = Path(source).read_bytes()
    with Path(destination).open("xb") as output:
        output.write(data)
    return digest(data)


def restore(backup_file, destination, trusted_digest):
    data = Path(backup_file).read_bytes()
    if digest(data) != trusted_digest:
        raise ValueError("backup integrity mismatch")
    # Only a new restore path; do not overwrite the damaged copy or other files.
    with Path(destination).open("xb") as output:
        output.write(data)
    return json.loads(data.decode("utf-8"))


def demo():
    modules = review_dependencies()
    print("dependencies:", ", ".join(modules), "; third-party=0; no installation")
    for caller, action in (("C1", "read"), ("C2", "read"), ("A1", "read"), ("C1", "export")):
        try:
            result = perform(PRINCIPALS[caller], action, "O15")
            print(caller, action, "O15 ALLOW", result["status"])
        except PermissionError as error:
            print(caller, action, "O15 DENY", str(error))
    event = safe_log(PRINCIPALS["C1"], "read", "O15", "allow", ORDERS["O15"]["email"], ORDERS["O15"]["token"])
    print("log:", json.dumps(event, sort_keys=True))
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        original = json.dumps(ORDERS, sort_keys=True).encode("utf-8")
        trusted = digest(original)  # Separate in-memory reference, not read from the backup.
        source, saved, restored = folder / "working.json", folder / "backup.json", folder / "restored.json"
        source.write_bytes(original)
        backup(source, saved)
        source.write_text("DAMAGED SYNTHETIC COPY", encoding="utf-8")
        recovered = restore(saved, restored, trusted)
        print("restore: trusted digest matched; O15=" + recovered["O15"]["status"] + "; damaged copy retained")
        saved.write_text("{}", encoding="utf-8")
        try:
            restore(saved, folder / "rejected.json", trusted)
        except ValueError as error:
            print("tampered backup: REJECT", str(error))
        print("temporary synthetic files removed on exit")
    print("trusted principals are fixtures; no login, network or universal security guarantee")


if __name__ == "__main__":
    demo()
