import json
from pathlib import Path

from src.core.common.instance_generator import (
    generate_instance,
    generate_noisy_addresses,
)
from src.core.io.instance_json import save_instance


ROOT = Path(__file__).resolve().parents[1]
SEED_BASE = 2026

SIZES = {
    "small": (8, 10, 12, 15, 20),
    "medium": (100,),
    "large": (1000, 10000),
}


def main() -> None:
    for size_group, customer_counts in SIZES.items():
        for count in customer_counts:
            seed = SEED_BASE + count
            instance = generate_instance(count, seed)
            path = ROOT / "data" / "instances" / size_group / f"instance_{count}.json"
            save_instance(instance, path, seed)
            print(f"Wrote {path.relative_to(ROOT)} (seed={seed})")

    noisy_seed = SEED_BASE + 100_000
    medium_instance = generate_instance(100, SEED_BASE + 100)
    noisy_records = generate_noisy_addresses(
        medium_instance.customers,
        noisy_seed,
    )

    noisy_path = ROOT / "data" / "noisy_addresses" / "noisy_addresses.json"
    noisy_path.parent.mkdir(parents=True, exist_ok=True)
    with noisy_path.open("w", encoding="utf-8") as file:
        json.dump(
            {"seed": noisy_seed, "records": noisy_records},
            file,
            indent=2,
            ensure_ascii=False,
        )
        file.write("\n")

    print(f"Wrote {noisy_path.relative_to(ROOT)} (seed={noisy_seed})")


if __name__ == "__main__":
    main()