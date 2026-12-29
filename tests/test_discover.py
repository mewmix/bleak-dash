from types import SimpleNamespace

from dash.robot import _select_robot

UUID = "af237777-879d-6186-1f49-deca0e85d9c1"


def scanned(*rows):
    return {addr: (SimpleNamespace(name=name, address=addr),
                   SimpleNamespace(service_uuids=uuids, rssi=rssi, local_name=name))
            for name, addr, uuids, rssi in rows}


def test_renamed_robot_found_by_service_uuid():
    found = _select_robot(scanned(("Kitty", "AA:01", [UUID.upper()], -60)))
    assert found[0].name == "Kitty"
    assert found[1] is None


def test_known_name_without_advertised_uuid():
    found = _select_robot(scanned(("Dot", "AA:02", [], -70)))
    assert found[1] == "dot"


def test_unrelated_device_ignored():
    assert _select_robot(scanned(("Headphones", "AA:03", [], -40))) is None


def test_strongest_signal_wins_and_name_selects():
    both = scanned(("Dash", "AA:04", [UUID], -80),
                   ("Kitty", "AA:05", [UUID], -55))
    assert _select_robot(both)[0].name == "Dash"  # known name beats signal
    assert _select_robot(both, name="Dash")[0].address == "AA:04"
    assert _select_robot(both, address="aa:04")[0].name == "Dash"


def test_local_name_matches_when_device_name_is_an_alias():
    rows = {"AA:06": (SimpleNamespace(name="alias", address="AA:06"),
                      SimpleNamespace(service_uuids=[UUID], rssi=-60,
                                      local_name="Kitty"))}
    assert _select_robot(rows, name="Kitty")[0].address == "AA:06"
