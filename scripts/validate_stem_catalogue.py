"""Validate the STEM Myanmar project catalogue without network access."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
catalogue_path = ROOT / "data-layer" / "stem-projects.json"
catalogue = json.loads(catalogue_path.read_text(encoding="utf-8"))

expected = {
    "smart-water-guardians",
    "smart-irrigation-system",
    "earthquake-resistant-building",
    "electricity-detective",
    "waste-to-energy-challenge",
}
projects = catalogue.get("projects", [])
ids = {item.get("id") for item in projects}
assert len(projects) == 5, f"Expected exactly five library projects; found {len(projects)}"
assert ids == expected, f"Unexpected project IDs: {ids ^ expected}"

required_fields = ("title", "overview", "missions", "tools", "safety", "assessment", "curriculum_mapping")
for project in projects:
    for field in required_fields:
        assert project.get(field), f"{project.get('id')} is missing {field}"
    assert len(project["missions"]) >= 4, f"{project['id']} needs at least four missions"
    for mission in project["missions"]:
        assert mission.get("title") and mission.get("objective") and mission.get("steps")
        assert isinstance(mission.get("xp"), int) and mission["xp"] > 0

pilot_units = catalogue.get("pilot_units", [])
assert any(p.get("id") == "gas-lab-challenge" for p in pilot_units), "Grade 11 Gas Lab pilot unit missing"
water = next(p for p in projects if p["id"] == "smart-water-guardians")
assert water.get("pilot_unit") is True, "Grade 10 Smart Water Guardians pilot marker missing"

print("PASS: five complete project catalogue records")
print("PASS: each library project has at least four missions, tools, safety notes and assessment criteria")
print("PASS: separate Grade 11 Gas Lab Challenge pilot unit")
print("NOTE: textbook chapter alignment and classroom readiness still require human verification")
