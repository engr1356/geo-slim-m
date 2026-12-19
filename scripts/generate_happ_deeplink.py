
import base64
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = ROOT / "config" / "happ-routing.json"
OUTPUT = ROOT / "ROUTING.DEEPLINK"
OUTPUT_VERSIONED = ROOT / "ROUTING_VERSIONED.DEEPLINK"

def main():
    with TEMPLATE.open("r", encoding="utf-8") as f:
        profile = json.load(f)

    # Проверяем обязательные поля
    required = ("Name", "Geoipurl", "Geositeurl")
    for key in required:
        if not profile.get(key):
            raise ValueError(f"Missing required field: {key}")

    # Timestamp обновления геофайлов
    profile["LastUpdated"] = int(time.time())

    # Happ: пустые массивы исключаем из JSON,
    # поскольку это повышает совместимость с парсером приложения.
    profile = {
        key: value
        for key, value in profile.items()
        if value != []
    }

    # Компактный JSON без лишних пробелов
    payload = json.dumps(
        profile,
        ensure_ascii=False,
        separators=(",", ":")
    )

    # Base64 URL-safe без символов padding
    encoded = base64.urlsafe_b64encode(
        payload.encode("utf-8")
    ).decode("ascii").rstrip("=")

    link = f"happ://routing/onadd/{encoded}"

    OUTPUT.write_text(link + "\n", encoding="utf-8")

    print(f"Generated: {OUTPUT}")
    print(f"Link length: {len(link)} bytes")

    # Создаём второй диплинк, если передан номер релиза
    if len(sys.argv) >= 2:
        release_tag = sys.argv[1]
        versioned_profile = profile.copy()

        base_url = "https://github.com/engr1356/geo-slim-m/releases/download"
        versioned_profile["Geoipurl"] = f"{base_url}/{release_tag}/geoip.dat"
        versioned_profile["Geositeurl"] = f"{base_url}/{release_tag}/geosite.dat"

        versioned_payload = json.dumps(
            versioned_profile,
            ensure_ascii=False,
            separators=(",", ":")
        )

        versioned_encoded = base64.urlsafe_b64encode(
            versioned_payload.encode("utf-8")
        ).decode("ascii").rstrip("=")

        versioned_link = f"happ://routing/onadd/{versioned_encoded}"
        OUTPUT_VERSIONED.write_text(versioned_link + "\n", encoding="utf-8")

        print(f"Generated: {OUTPUT_VERSIONED}")
        print(f"Release tag: {release_tag}")
        print(f"Link length: {len(versioned_link)} bytes")


if __name__ == "__main__":
    main()
