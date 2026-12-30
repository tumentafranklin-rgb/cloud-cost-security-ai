from pathlib import Path

import costs
import priorities
import savings
import security

DATA = Path(__file__).parent.parent / "data"
SAFE = {"public": "no", "open_to_internet": "", "encrypted": "yes", "key_age_days": ""}


def risks(resource_id, **changes):
    return [item[0] for item in security.check(resource_id, SAFE | changes)]


def test_safe_resource_has_no_problems():
    assert risks("bucket-a") == []


def test_public_storage_is_critical():
    assert risks("bucket-a", public="yes") == ["Critical"]


def test_open_login_port_is_high():
    assert risks("i-a", open_to_internet="22 443") == ["High"]


def test_public_website_is_allowed():
    assert risks("lb-a", public="yes", open_to_internet="443") == []


def test_key_is_old_only_after_90_days():
    assert risks("key-a", key_age_days="90") == []
    assert risks("key-a", key_age_days="91") == ["High"]


def test_missing_encryption_is_medium():
    assert risks("vol-a", encrypted="no") == ["Medium"]


def test_list_joins_cost_and_security_in_the_right_order():
    rows = costs.load_billing(DATA / "billing.csv")
    saved = savings.find_savings(rows, savings.load_resources(DATA / "resources.csv"))
    risky = security.find_problems(security.load_settings(DATA / "security.csv"))
    owners = {row["resource_id"]: row["team"] for row in rows}
    result = priorities.fix_first(saved, risky, owners)

    assert [(item["Risk"], item["Resource"]) for item in result] == [
        ("Critical", "bucket-exports"),
        ("High", "i-old-test"),
        ("High", "key-old-deploy"),
        ("Medium", "vol-orphan-1"),
        ("Cost only", "i-batch-01"),
        ("Cost only", "vol-orphan-2"),
    ]
    old_test = result[1]
    assert "port 22" in old_test["Problem"] and "idle" in old_test["Problem"]
    assert old_test["Saving per month"] == 203.57