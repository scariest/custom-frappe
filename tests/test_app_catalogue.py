import json
import re
import unittest
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
GITHUB = "https://github.com/"
EXPECTED_APPS = {
    "frappe/erpnext": "version-15",
    "frappe/hrms": "version-15",
    "frappe/insights": "version-3",
    "frappe/print_designer": "main",
    "defendicon/POS-Awesome-V15": "develop",
    "frappe/builder": "develop",
    "lajidey-foss/water_prod_app": "develop",
    "ardentpros/moving_balance_app": "main",
    "frappe/lending": "version-15",
    "frappe/telephony": "develop",  # required by Helpdesk
    "frappe/helpdesk": "version-15",
    "lajidey-foss/optima_sme": "Main",
    "lajidey-foss/EPCIC": "main",
}


def read_build_settings():
    lines = (ROOT / ".env").read_text().splitlines()
    pairs = (line.split("=", 1) for line in lines if re.match(r"\w+=", line))
    return dict(pairs)


def read_app_entries():
    template = Template((ROOT / "apps.json.template").read_text())
    return json.loads(template.substitute(read_build_settings()))


def read_app_catalogue():
    apps = read_app_entries()
    return {app["url"].removeprefix(GITHUB): app["branch"] for app in apps}


class AppCatalogueTest(unittest.TestCase):
    
    def test_bundles_exactly_the_expected_apps_from_their_branches(self):
        self.assertEqual(read_app_catalogue(), EXPECTED_APPS)

    def test_lists_each_repository_once(self):
        urls = [app["url"] for app in read_app_entries()]
        self.assertCountEqual(urls, set(urls))

    def test_lists_required_apps_before_their_dependants(self):
        order = list(read_app_catalogue())
        for required, dependant in [("erpnext", "lending"), ("telephony", "helpdesk")]:
            with self.subTest(dependant=dependant):
                self.assertIn(f"frappe/{required}", order)
                self.assertIn(f"frappe/{dependant}", order)
                self.assertLess(
                    order.index(f"frappe/{required}"), order.index(f"frappe/{dependant}")
                )


if __name__ == "__main__":
    unittest.main()