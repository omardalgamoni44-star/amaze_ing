from typing import Dict, Tuple


def read_config(filename: str) -> Dict:
    """Read maze configuration from a file."""

    config = {}

    with open(filename, "r") as file:

        for line in file:

            key, value = line.strip().split("=")

            config[key] = value


    config["WIDTH"] = int(config["WIDTH"])
    config["HEIGHT"] = int(config["HEIGHT"])

    x, y = config["ENTRY"].split(",")
    config["ENTRY"] = (int(x), int(y))

    x, y = config["EXIT"].split(",")
    config["EXIT"] = (int(x), int(y))

    config["PERFECT"] = (
        config["PERFECT"] == "True"
    )

    return config