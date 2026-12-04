"""Rank adjacent CIELAB swatches using Euclidean color difference."""

from math import dist, fsum, isfinite


def number(value, field, lower, upper):
    if type(value) not in (int, float) or not lower <= value <= upper or not isfinite(value):
        raise ValueError(f"{field} must be a finite number between {lower} and {upper}.")
    return float(value)


def label(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string.")
    return value.strip()


def coordinates(value):
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError("lab must contain three numbers [L*, a*, b*].")
    return tuple(number(x, "L*" if i == 0 else "a* or b*", 0 if i == 0 else -1000, 100 if i == 0 else 1000)
                 for i, x in enumerate(value))


def analyze(data):
    limit = data.get("limit")
    if limit is not None:
        limit = number(limit, "limit", 0, 3000)
    strips = data.get("strips")
    if not isinstance(strips, list) or not strips:
        raise ValueError("Provide at least one strip.")
    summary = {}
    distances = []
    for strip in strips:
        if not isinstance(strip, dict):
            raise ValueError("Each strip must be an object.")
        name = label(strip.get("name"), "strip name")
        if name in summary:
            raise ValueError(f"duplicate strip name {name}")
        swatches = strip.get("swatches")
        if not isinstance(swatches, list) or not swatches:
            raise ValueError(f"{name} must contain at least one swatch.")
        seen = set()
        previous = None
        strip_steps = []
        for swatch in swatches:
            if not isinstance(swatch, dict):
                raise ValueError(f"Each swatch in {name} must be an object.")
            swatch_id = label(swatch.get("id"), "swatch ID")
            if swatch_id in seen:
                raise ValueError(f"{name}: duplicate swatch ID {swatch_id}")
            seen.add(swatch_id)
            lab = coordinates(swatch.get("lab"))
            if previous is not None:
                before, old_lab = previous
                step = dist(old_lab, lab)
                strip_steps.append(step)
                distances.append((step, name, before, swatch_id))
            previous = swatch_id, lab
        summary[name] = {
            "step_count": len(strip_steps),
            "mean_difference": round(fsum(strip_steps) / len(strip_steps), 6) if strip_steps else None,
            "largest_difference": round(max(strip_steps), 6) if strip_steps else None,
        }
    distances.sort(key=lambda row: -row[0])
    return {
        "limit": limit,
        "strips": summary,
        "ranked_steps": [
            {"strip": name, "before": before, "after": after, "difference": round(step, 6),
             "above_limit": None if limit is None else step > limit}
            for step, name, before, after in distances
        ],
    }


def render(report):
    limit = report["limit"]
    limit_label = "none" if limit is None else f"{limit:g}"
    lines = [f'Adjacent differences  {len(report["ranked_steps"])}    Limit  {limit_label}',
             "", "Strip             Step                   Delta E*ab"]
    for step in report["ranked_steps"][:10]:
        jump = f'{step["before"]} -> {step["after"]}'
        flag = "  ABOVE LIMIT" if step["above_limit"] else ""
        lines.append(f'{step["strip"]:17} {jump:22} {step["difference"]:10.3f}{flag}')
    if len(report["ranked_steps"]) > 10:
        lines.append("See the JSON report for all ranked steps.")
    return "\n".join(lines)
