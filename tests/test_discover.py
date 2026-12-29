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


def conflicting(cached, advertised, uuids=(UUID,)):
    return {"AA:07": (SimpleNamespace(name=cached, address="AA:07"),
                      SimpleNamespace(service_uuids=list(uuids), rssi=-60,
                                      local_name=advertised))}


def test_advertised_name_wins_over_cached_name():
    # A stale cached name must not reclassify the robot: picking the
    # cached "Dot" here would drop the Dash-specific methods.
    assert _select_robot(conflicting("Dot", "Dash"))[1] == "dash"
    assert _select_robot(conflicting("Dash", "Dot"))[1] == "dot"


def test_renamed_advertised_name_beats_cached_known_name():
    assert _select_robot(conflicting("Dash", "Kitty"))[1] is None
    # Without the service UUID, a cached known name alone does not
    # make a device that advertises another name a robot.
    assert _select_robot(conflicting("Dash", "Kitty", uuids=())) is None


def test_cached_name_used_when_nothing_advertised():
    assert _select_robot(conflicting("Dash", None, uuids=()))[1] == "dash"
