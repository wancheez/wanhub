from app.services.device import get_device_info


def test_get_device_info() -> None:
    info = get_device_info()
    assert info.hostname
    assert isinstance(info.model, str)
    assert isinstance(info.kernel, str)
    assert isinstance(info.cpu_count, int)
    assert isinstance(info.memory_total_mb, int)
    assert isinstance(info.disk_total_gb, float)
