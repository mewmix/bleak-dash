from dash.robot import DashRobot


def test_drive_payload():
    pack = DashRobot._drive_payload
    assert pack(0, 0) == bytearray([0x00, 0x00, 0x00])
    assert pack(120, 0) == bytearray([0x78, 0x00, 0x00])
    assert pack(-120, 0) == bytearray([0x88, 0x00, 0x07])
    assert pack(0, 120) == bytearray([0x00, 0x78, 0x00])
    assert pack(0, -120) == bytearray([0x00, 0x88, 0x38])
    assert pack(300, -300) == bytearray([0x2c, 0xd4, 0x31])
    assert pack(2048, -2048) == bytearray([0xff, 0x00, 0x23])
