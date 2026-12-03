"""Safe file-impact telemetry simulator for an isolated SOC homelab.

This utility is intentionally limited to C:\\SOC_Lab_Dummy and creates only
synthetic text records. It is not a general-purpose file encryption tool.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

LAB_DIR = Path(r"C:\SOC_Lab_Dummy")
KEY_PATH = Path(r"C:\SOC_Simulator\session.key")
SAMPLE_COUNT = 6


def require_lab_directory() -> None:
    """Refuse to operate if the configured lab directory is changed."""
    if str(LAB_DIR).lower() != r"c:\soc_lab_dummy":
        raise RuntimeError("Safety check failed: LAB_DIR must remain C:\\SOC_Lab_Dummy.")
    LAB_DIR.mkdir(parents=True, exist_ok=True)


def create_samples() -> None:
    require_lab_directory()
    for idx in range(1, SAMPLE_COUNT + 1):
        file_path = LAB_DIR / f"sample_record_{idx}.txt"
        if file_path.exists():
            print(f"[!] Keeping existing file: {file_path.name}")
            continue
        file_path.write_text(
            f"Lab sample record {idx} for SOC telemetry testing.\\n",
            encoding="utf-8",
        )
    print(f"[+] Sample records are ready in {LAB_DIR}")


def run_transform() -> None:
    require_lab_directory()
    if not any(LAB_DIR.glob("sample_record_*.txt")):
        raise RuntimeError("No sample records found. Run the create command first.")

    KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if KEY_PATH.exists():
        raise RuntimeError(
            f"A key already exists at {KEY_PATH}. Restore the previous run first; "
            "refusing to overwrite the recovery key."
        )

    key = Fernet.generate_key()
    KEY_PATH.write_bytes(key)
    fernet = Fernet(key)

    transformed_count = 0
    for idx in range(1, SAMPLE_COUNT + 1):
        source = LAB_DIR / f"sample_record_{idx}.txt"
        if not source.is_file():
            continue
        target = source.with_name(source.name + ".bak_sim")
        if target.exists():
            raise RuntimeError(f"Refusing to overwrite existing output: {target.name}")
        encrypted = fernet.encrypt(source.read_bytes())
        target.write_bytes(encrypted)
        source.unlink()
        transformed_count += 1

    (LAB_DIR / "LAB_NOTICE.txt").write_text(
        "SOC lab simulation only: synthetic sample records were transformed.\\n",
        encoding="utf-8",
    )
    print(f"[!] Transformed {transformed_count} synthetic sample files.")
    print(f"[!] Recovery key saved locally at: {KEY_PATH}")


def run_restore() -> None:
    require_lab_directory()
    if not KEY_PATH.is_file():
        raise RuntimeError(f"Recovery key not found: {KEY_PATH}")

    fernet = Fernet(KEY_PATH.read_bytes())
    restored_count = 0
    for encrypted_file in sorted(LAB_DIR.glob("sample_record_*.txt.bak_sim")):
        original = encrypted_file.with_name(encrypted_file.name.removesuffix(".bak_sim"))
        if original.exists():
            raise RuntimeError(
                f"Refusing to overwrite existing original file: {original.name}"
            )
        try:
            plaintext = fernet.decrypt(encrypted_file.read_bytes())
        except InvalidToken as exc:
            raise RuntimeError(
                f"Could not decrypt {encrypted_file.name}; key may not match."
            ) from exc
        original.write_bytes(plaintext)
        encrypted_file.unlink()
        restored_count += 1

    print(f"[+] Restored {restored_count} synthetic sample files.")
    print("[+] Keep the key until you have verified the restored files.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("create", "transform", "restore"))
    args = parser.parse_args()

    if args.action == "create":
        create_samples()
    elif args.action == "transform":
        run_transform()
    else:
        run_restore()


if __name__ == "__main__":
    main()
