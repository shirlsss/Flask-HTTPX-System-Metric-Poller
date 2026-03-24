"""Test suite for agent_api Flask routes.

Uses the ``mock_psutil`` fixture to stub out all psutil and platform calls,
then exercises each API endpoint via the Flask test client.

Note:
    The ``mock_psutil`` fixture is not imported here — it is defined in
    conftest.py, a special file that pytest automatically discovers. Any
    fixture in conftest.py is available to all test files in the same
    directory without an explicit import.
"""

import pytest

from agent_api import create_app

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def client(mock_psutil):
    """Creates a Flask test client with all psutil/platform calls mocked.

    This fixture depends on ``mock_psutil``, which pytest automatically
    provides from conftest.py (no import needed). By listing it as a
    parameter, pytest knows to run ``mock_psutil`` first so that all
    system calls are stubbed before the Flask app is created.

    Args:
        mock_psutil: Fixture from conftest.py that replaces psutil and
            platform functions with fakes returning fixed values.

    Returns:
        FlaskClient: A test client for the agent API.
    """
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_api_status(client):
    """Test that GET /api/status returns ok.

    Args:
        client (FlaskClient): Fixture defined above that provides a Flask
            test client. pytest automatically injects it when the test
            function lists it as a parameter.
    """
    response = client.get("/api/status")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_api_cpu_count(client):
    """Test that GET /api/cpu_count returns the stubbed CPU count.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/cpu_count")
    assert response.status_code == 200
    assert response.get_json()["cpu_count"] == 4


def test_api_cpu_percent(client):
    """Test that GET /api/cpu_percent returns the stubbed CPU usage.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/cpu_percent")
    assert response.status_code == 200
    assert response.get_json()["cpu_percent"] == 12.5


def test_api_memory(client):
    """Test that GET /api/memory returns the stubbed memory statistics.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/memory")
    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == 8000
    assert data["used"] == 4000
    assert data["percent"] == 50.0


def test_api_disks(client):
    """Test that GET /api/disks returns the stubbed disk information.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/disks")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["disks"]) == 1
    assert data["disks"][0]["device"] == "sda1"
    assert data["disks"][0]["mountpoint"] == "/"


def test_api_network(client):
    """Test that GET /api/network returns the stubbed network information.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/network")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["network"]) == 1
    assert data["network"][0]["name"] == "eth0"
    assert "192.168.1.2" in data["network"][0]["ips"]


def test_api_metrics(client):
    """Test that GET /api/metrics returns a complete metrics report.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/metrics")
    assert response.status_code == 200
    data = response.get_json()
    assert data["cpu_count"] == 4
    assert data["cpu_percent"] == 12.5
    assert data["os_type"] == "Linux"
    assert data["os_version"] == "5.15.0"
    assert "timestamp" in data
    assert "memory" in data
    assert "disks" in data
    assert "network" in data


def test_api_invalid_route(client):
    """Test that a non-existent route returns 404.

    Args:
        client (FlaskClient): Fixture providing the Flask test client
            (see ``client`` fixture above).
    """
    response = client.get("/api/nonexistent")
    assert response.status_code == 404


def test_api_disks_multiple(mock_psutil, monkeypatch):
    """Test that GET /api/disks returns multiple disk partitions.

    Overrides the single-disk stubs from ``mock_psutil`` with two
    partitions, then verifies the API returns both.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
        monkeypatch (pytest.MonkeyPatch): Built-in pytest fixture used
            to override the disk stubs already set by ``mock_psutil``.
    """

    class DiskPartA:
        """Stub for the first disk partition."""

        device = "sda1"
        mountpoint = "/"
        fstype = "ext4"

    class DiskPartB:
        """Stub for the second disk partition."""

        device = "sdb1"
        mountpoint = "/data"
        fstype = "xfs"

    class DiskUsageA:
        """Stub for disk usage on partition A."""

        total = 50000
        used = 20000
        free = 30000
        percent = 40.0

    class DiskUsageB:
        """Stub for disk usage on partition B."""

        total = 100000
        used = 80000
        free = 20000
        percent = 80.0

    usage_map = {"/": DiskUsageA(), "/data": DiskUsageB()}

    # NOTE FOR STUDENTS: The lines below use named functions instead of
    # more common lambda expressions.
    # A lambda is just a shorthand for a small one-expression function.
    #
    # For example:
    #     lambda: [DiskPartA(), DiskPartB()]
    #
    # is equivalent to:
    #     def fake_disk_partitions():
    #         return [DiskPartA(), DiskPartB()]
    # And:
    #     lambda mountpoint: usage_map[mountpoint]
    #
    # is equivalent to:
    #     def fake_disk_usage(mountpoint):
    #         return usage_map[mountpoint]
    def fake_disk_partitions():
        return [DiskPartA(), DiskPartB()]

    def fake_disk_usage(mountpoint):
        return usage_map[mountpoint]

    monkeypatch.setattr("psutil.disk_partitions", fake_disk_partitions)
    monkeypatch.setattr("psutil.disk_usage", fake_disk_usage)

    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        response = test_client.get("/api/disks")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data["disks"]) == 2
    assert data["disks"][0]["device"] == "sda1"
    assert data["disks"][0]["mountpoint"] == "/"
    assert data["disks"][1]["device"] == "sdb1"
    assert data["disks"][1]["mountpoint"] == "/data"


def test_api_network_multiple(mock_psutil, monkeypatch):
    """Test that GET /api/network returns multiple network interfaces.

    Overrides the single-interface stubs from ``mock_psutil`` with two
    interfaces, then verifies the API returns both.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
        monkeypatch (pytest.MonkeyPatch): Built-in pytest fixture used
            to override the network stubs already set by ``mock_psutil``.
    """
    from tests.conftest import FakeAddress, FakeIOCounters

    class FakeAddressWlan:
        """Stub for a Wi-Fi network address."""

        class FakeFamily:
            """Stub for the address family enum."""

            name = "AF_INET"

        family = FakeFamily()
        address = "10.0.0.5"

    # NOTE FOR STUDENTS: The lines below use named functions instead of
    #  commonly used lambda expressions.  For example:
    def fake_net_if_addrs():
        return {"eth0": [FakeAddress()], "wlan0": [FakeAddressWlan()]}

    def fake_net_io_counters(pernic=True):
        return {
            "eth0": FakeIOCounters(3000, 4000),
            "wlan0": FakeIOCounters(500, 750),
        }

    monkeypatch.setattr("psutil.net_if_addrs", fake_net_if_addrs)
    monkeypatch.setattr("psutil.net_io_counters", fake_net_io_counters)

    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        response = test_client.get("/api/network")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data["network"]) == 2
    names = {dev["name"] for dev in data["network"]}
    assert names == {"eth0", "wlan0"}


def test_api_metrics_multiple_disks(mock_psutil, monkeypatch):
    """Test that GET /api/metrics includes multiple disk partitions.

    Overrides the single-disk stubs from ``mock_psutil`` with two
    partitions, then verifies the ``disks`` list inside the full
    metrics response contains both entries.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
        monkeypatch (pytest.MonkeyPatch): Built-in pytest fixture used
            to override the disk stubs already set by ``mock_psutil``.
    """

    class DiskPartA:
        """Stub for the first disk partition."""

        device = "sda1"
        mountpoint = "/"
        fstype = "ext4"

    class DiskPartB:
        """Stub for the second disk partition."""

        device = "sdb1"
        mountpoint = "/data"
        fstype = "xfs"

    class DiskUsageA:
        """Stub for disk usage on partition A."""

        total = 50000
        used = 20000
        free = 30000
        percent = 40.0

    class DiskUsageB:
        """Stub for disk usage on partition B."""

        total = 100000
        used = 80000
        free = 20000
        percent = 80.0

    usage_map = {"/": DiskUsageA(), "/data": DiskUsageB()}

    # NOTE FOR STUDENTS: See earlier test for explanation of named
    # functions vs. lambda expressions.
    def fake_disk_partitions():
        return [DiskPartA(), DiskPartB()]

    def fake_disk_usage(mountpoint):
        return usage_map[mountpoint]

    monkeypatch.setattr("psutil.disk_partitions", fake_disk_partitions)
    monkeypatch.setattr("psutil.disk_usage", fake_disk_usage)

    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        response = test_client.get("/api/metrics")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data["disks"]) == 2
    assert data["disks"][0]["device"] == "sda1"
    assert data["disks"][0]["percent"] == 40.0
    assert data["disks"][1]["device"] == "sdb1"
    assert data["disks"][1]["percent"] == 80.0
    assert data["cpu_count"] == 4
    assert "timestamp" in data


def test_api_metrics_multiple_network(mock_psutil, monkeypatch):
    """Test that GET /api/metrics includes multiple network interfaces.

    Overrides the single-interface stubs from ``mock_psutil`` with two
    interfaces, then verifies the ``network`` list inside the full
    metrics response contains both entries.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
        monkeypatch (pytest.MonkeyPatch): Built-in pytest fixture used
            to override the network stubs already set by ``mock_psutil``.
    """
    from tests.conftest import FakeAddress, FakeIOCounters

    class FakeAddressWlan:
        """Stub for a Wi-Fi network address."""

        class FakeFamily:
            """Stub for the address family enum."""

            name = "AF_INET"

        family = FakeFamily()
        address = "10.0.0.5"

    def fake_net_if_addrs():
        return {"eth0": [FakeAddress()], "wlan0": [FakeAddressWlan()]}

    def fake_net_io_counters(pernic=True):
        return {
            "eth0": FakeIOCounters(3000, 4000),
            "wlan0": FakeIOCounters(500, 750),
        }

    monkeypatch.setattr("psutil.net_if_addrs", fake_net_if_addrs)
    monkeypatch.setattr("psutil.net_io_counters", fake_net_io_counters)

    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        response = test_client.get("/api/metrics")

    assert response.status_code == 200
    data = response.get_json()
    assert len(data["network"]) == 2
    names = {dev["name"] for dev in data["network"]}
    assert names == {"eth0", "wlan0"}
    assert data["cpu_count"] == 4
    assert "timestamp" in data
