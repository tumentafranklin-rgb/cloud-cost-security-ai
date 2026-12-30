"""Join cost and security problems into one list, most urgent first."""

import costs

ORDER = ["Critical", "High", "Medium", "Cost only"]


def fix_first(savings_found, security_found, owners):
    savings_by_id = {item["Resource"]: item for item in savings_found}
    combined = []

    for resource_id in savings_by_id.keys() | security_found.keys():
        saving = savings_by_id.get(resource_id)
        problems = security_found.get(resource_id, [])

        texts = [problem for _, problem, _ in problems]
        actions = [action for _, _, action in problems]
        risk = min((risk for risk, _, _ in problems), key=ORDER.index, default="Cost only")
        if saving:
            texts.append(saving["Problem"])
            actions.append(saving["What to do"])

        combined.append(
            {
                "Risk": risk,
                "Resource": resource_id,
                "Owner": owners.get(resource_id, costs.NO_OWNER),
                "Problem": ". ".join(texts),
                "What to do": ". ".join(actions),
                "Saving per month": saving["Saving per month"] if saving else 0.0,
            }
        )

    return sorted(
        combined,
        key=lambda item: (
            ORDER.index(item["Risk"]),
            -item["Saving per month"],
            item["Resource"],
        ),
    )