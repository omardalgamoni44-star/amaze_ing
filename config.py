from typing import Dict


def read_config(filename: str) -> Dict[str, str]:
    """Read maze configuration from a file."""

    config: Dict[str, str] = {}

    with open(filename, "r") as file:

        for line in file:

            line = line.strip()

            if not line:
                continue

            if line.startswith("#"):
                continue

            if "=" not in line:
                raise ValueError(
                    f"Invalid configuration line: {line}"
                )

            key, value = line.split("=", 1)

            key = key.strip().upper()
            value = value.strip()

            if key in config:
                raise ValueError(
                    f"Duplicate configuration key: {key}"
                )
            config[key] = value
    return config
