"""
Create user_data/config.private.json (gitignored) with the dashboard login.

Run it once on the machine that runs the bot, through Docker:

    docker compose run --rm --entrypoint python freqtrade /freqtrade/user_data/setup/make_private_config.py

It asks for the dashboard username and password and generates the random
jwt_secret_key and ws_token. The password is never printed or stored anywhere else.
"""

import getpass
import json
import secrets
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "config.private.json"


def main() -> int:
    if TARGET.exists():
        answer = input(f"{TARGET.name} already exists. Overwrite it? [y/N] ").strip().lower()
        if answer != "y":
            print("Left it unchanged.")
            return 0

    username = input("Dashboard username: ").strip()
    if not username:
        print("Username can't be empty.")
        return 1

    password = getpass.getpass("Dashboard password: ")
    if password != getpass.getpass("Repeat password: "):
        print("Passwords didn't match. Nothing was written.")
        return 1
    if len(password) < 8:
        print("Use at least 8 characters. Nothing was written.")
        return 1

    private = {
        "api_server": {
            "username": username,
            "password": password,
            "jwt_secret_key": secrets.token_hex(32),
            "ws_token": secrets.token_urlsafe(32),
        }
    }
    TARGET.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET.name}. It is gitignored; keep it off GitHub.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
