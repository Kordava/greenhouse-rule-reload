"""Apply versioned greenhouse temperature rules to a stream of operator commands."""

import json
import sys


class Rules:
    """Hold one fully validated threshold and its version."""

    def __init__(self):
        """Start with version one and a threshold of 23 degrees Celsius."""
        self.active = (1, 23)

    def apply(self, command):
        """Apply a command and report the active threshold and outcome."""
        result = {}
        try:
            if command["op"] == "reload":
                result["status"] = self.reload(command["version"], command["threshold"])
            elif command["op"] == "measure":
                temperature = command["temperature"]
                if not valid_temperature(temperature):
                    raise ValueError("invalid measurement")
                result.update(status="measured", cooling=temperature >= self.active[1])
            else:
                raise ValueError("unknown operation")
        except (KeyError, TypeError, ValueError) as error:
            result = {"status": "rejected", "reason": str(error)}
        result["version"], result["threshold"] = self.active
        return result

    def reload(self, version, threshold):
        """Replace the pair only when its new version and value pass validation."""
        current_version, current_value = self.active
        if type(version) is not int or version < current_version:
            raise ValueError("invalid or stale version")
        if not valid_temperature(threshold):
            raise ValueError("threshold must be between 0 and 50 °C")
        if version == current_version:
            if threshold != current_value:
                raise ValueError("version already names a different threshold")
            return "unchanged"
        self.active = (version, threshold)
        return "applied"


def valid_temperature(value):
    """Accept only numerical Celsius values in the simulator's working range."""
    return type(value) in (float, int) and 0 <= value <= 50


def main():
    """Process one JSON command per input line using a single running instance."""
    rules = Rules()
    for line in sys.stdin:
        try:
            data = json.loads(line)
        except ValueError:
            result = {"status": "rejected", "reason": "invalid JSON",
                      "version": rules.active[0], "threshold": rules.active[1]}
        else:
            result = rules.apply(data)
        print(json.dumps(result, sort_keys=True, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
