# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: Includes a test for cheeky hostnames. Data can be naughty, so the HTML escapes
# it.

from html.parser import HTMLParser

from rackpulse import dashboard, diagnostics, simulator, triage


def render(name="night-shift", seed=7):
    sc = simulator.build_scenario(name, seed=seed)
    findings = diagnostics.diagnose_fleet(sc.fleet)
    incidents = triage.open_incidents(findings, sc.now)
    return sc, dashboard.render(sc.fleet, findings, incidents, sc.now, sc.name)


class TagCounter(HTMLParser):
    def __init__(self):
        super().__init__()
        self.classes: list[str] = []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class")
        if cls:
            self.classes.extend(cls.split())


def test_one_slot_per_server_and_one_box_per_rack():
    sc, html = render()
    parser = TagCounter()
    parser.feed(html)
    assert parser.classes.count("slot") == sc.fleet.server_count
    assert parser.classes.count("rack") == len(sc.fleet.racks)


def test_rack_level_incident_gets_a_red_border():
    sc, html = render("tor-down")
    assert html.count("rack alert") == 1


def test_every_status_has_an_icon_not_just_a_colour():
    _, html = render()
    for _, icon, label in dashboard.STATUS.values():
        assert icon in html and label in html


def test_hostile_text_is_escaped():
    sc, _ = render("quiet-shift")
    sc.fleet.site = "<script>alert(1)</script>"
    html = dashboard.render(sc.fleet, [], [], sc.now)
    assert "<script>alert(1)" not in html
    assert "Nothing open" in html
