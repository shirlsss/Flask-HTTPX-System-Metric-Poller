"""Test suite for Monitor and related report dataclasses.

Uses the ``mock_psutil`` fixture to stub out all psutil and platform calls
so tests are deterministic and do not depend on real system information.

Note:
    The ``mock_psutil`` fixture is not imported here — it is defined in
    conftest.py, a special file that pytest automatically discovers. Any
    fixture in conftest.py is available to all test files in the same
    directory without an explicit import.
"""

from datetime import datetime

import pytest

from monitor import (
    DiskMetrics,
    MemoryMetrics,
    Monitor,
    MonitorMetrics,
    NetworkDeviceMetrics,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def sample_memory_report():
    """A MemoryMetrics with known test values.

    Returns:
        MemoryMetrics: Report with total=1000, used=500, percent=50.0.
    """
    return MemoryMetrics(total=1000, used=500, percent=50.0)


@pytest.fixture
def sample_monitor_report(sample_memory_report):
    """A complete MonitorMetrics with known test values.

    Args:
        sample_memory_report (MemoryMetrics): Fixture providing a MemoryMetrics.

    Returns:
        MonitorMetrics: A fully populated report for use in tests.
    """
    disk = DiskMetrics(
        device="sda1",
        mountpoint="/",
        fstype="ext4",
        total=10000,
        used=5000,
        free=5000,
        percent=50.0,
    )
    net = NetworkDeviceMetrics(
        name="eth0",
        ips=["192.168.1.2"],
        bytes_sent_since_last=100,
        bytes_recv_since_last=200,
    )
    return MonitorMetrics(
        timestamp=datetime(2024, 1, 1),
        os_type="Linux",
        os_version="5.15.0",
        cpu_count=4,
        cpu_percent=10.0,
        memory=sample_memory_report,
        disks=[disk],
        network=[net],
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_memory_report_str(sample_memory_report):
    """Test that MemoryMetrics produces the correct string representation.

    Args:
        sample_memory_report (MemoryMetrics): Fixture defined above that
            provides a MemoryMetrics instance with known test values.
            pytest automatically injects it when the test function lists
            it as a parameter.
    """
    # Act: Retrieve the string representation
    report_string = str(sample_memory_report)

    # Assert: Verify the string format is exactly as expected
    assert report_string == "MemoryMetrics(total=1000, used=500, percent=50.0)"


def test_monitor_metrics_cpu(mock_psutil):
    """Test that Monitor.metrics reports the correct CPU count and usage.

    Args:
        mock_psutil: Fixture from conftest.py that replaces psutil and
            platform functions with fakes returning fixed values. pytest
            discovers it automatically — no import needed.
    """
    # Arrange: Create a Monitor instance
    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify the CPU metrics match our stubs
    assert report.cpu_count == 4
    assert report.cpu_percent == 12.5


def test_monitor_metrics_memory(mock_psutil):
    """Test that Monitor.metrics reports the correct memory statistics.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
    """
    # Arrange: Create a Monitor instance
    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify the memory metrics match our stubs
    assert report.memory.total == 8000
    assert report.memory.used == 4000
    assert report.memory.percent == 50.0


def test_monitor_metrics_disks(mock_psutil):
    """Test that Monitor.metrics includes the correct disk entry.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
    """
    # Arrange: Create a Monitor instance
    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify the disk partitions match our stubs
    assert len(report.disks) == 1
    assert report.disks[0].device == "sda1"
    assert report.disks[0].mountpoint == "/"


def test_monitor_metrics_network(mock_psutil):
    """Test that Monitor.metrics includes the correct network device entry.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
    """
    # Arrange: Create a Monitor instance
    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify the network interfaces match our stubs
    assert len(report.network) == 1
    assert report.network[0].name == "eth0"
    assert report.network[0].ips == ["192.168.1.2"]


def test_monitor_metrics_has_timestamp(mock_psutil):
    """Test that Monitor.metrics includes a timestamp field.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
    """
    # Arrange: Create a Monitor instance
    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify a non-empty timestamp is present
    assert isinstance(report.timestamp, datetime)


def test_monitor_report_json_contains_cpu_count(sample_monitor_report):
    """Test that MonitorMetrics.to_json() includes the cpu_count field.

    Args:
        sample_monitor_report (MonitorMetrics): Fixture defined above that
            provides a fully populated MonitorMetrics instance.
    """
    # Act: Retrieve the JSON output
    json_output = sample_monitor_report.to_json()

    # Assert: Verify the CPU count is correctly serialized
    assert '"cpu_count": 4' in json_output


def test_monitor_report_json_contains_timestamp(sample_monitor_report):
    """Test that MonitorMetrics.to_json() includes the timestamp field.

    Args:
        sample_monitor_report (MonitorMetrics): Fixture defined above that
            provides a fully populated MonitorMetrics instance.
    """
    # Act: Retrieve the JSON output
    json_output = sample_monitor_report.to_json()

    # Assert: Verify the timestamp is correctly serialized
    assert '"timestamp": "2024-01-01T00:00:00"' in json_output


def test_monitor_metrics_multiple_disks(mock_psutil, monkeypatch):
    """Test that Monitor.metrics reports multiple disk partitions correctly.

    Overrides the single-disk stubs from ``mock_psutil`` with two partitions
    that have different usage stats, then verifies both appear in the report.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
        monkeypatch (pytest.MonkeyPatch): Built-in pytest fixture used here
            to override the disk stubs already set by ``mock_psutil``.
    """

    # Arrange: Define two disk partitions with distinct attributes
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
    # common lambda expressions.
    # A lambda is just a shorthand for a small
    # one-expression function.
    # For example:
    #     lambda: [DiskPartA(), DiskPartB()]
    # is equivalent to:
    #     def fake_disk_partitions():
    #         return [DiskPartA(), DiskPartB()]
    # And:
    #     lambda mountpoint: usage_map[mountpoint]
    # is equivalent to:
    #     def fake_disk_usage(mountpoint):
    #         return usage_map[mountpoint]
    def fake_disk_partitions():
        return [DiskPartA(), DiskPartB()]

    def fake_disk_usage(mountpoint):
        return usage_map[mountpoint]

    monkeypatch.setattr("psutil.disk_partitions", fake_disk_partitions)
    monkeypatch.setattr("psutil.disk_usage", fake_disk_usage)

    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify both disks are present with correct values
    assert len(report.disks) == 2

    assert report.disks[0].device == "sda1"
    assert report.disks[0].mountpoint == "/"
    assert report.disks[0].fstype == "ext4"
    assert report.disks[0].total == 50000
    assert report.disks[0].percent == 40.0

    assert report.disks[1].device == "sdb1"
    assert report.disks[1].mountpoint == "/data"
    assert report.disks[1].fstype == "xfs"
    assert report.disks[1].total == 100000
    assert report.disks[1].percent == 80.0


def test_monitor_metrics_multiple_network_interfaces(mock_psutil, monkeypatch):
    """Test that Monitor.metrics reports multiple network interfaces correctly.

    Overrides the single-interface stubs from ``mock_psutil`` with two
    interfaces that have different IPs and traffic counters.

    Args:
        mock_psutil: Fixture from conftest.py (see ``mock_psutil`` in
            conftest.py for details).
        monkeypatch (pytest.MonkeyPatch): Built-in pytest fixture used here
            to override the network stubs already set by ``mock_psutil``.
    """
    from tests.conftest import FakeAddress, FakeIOCounters

    # Arrange: Define two network interfaces

    class FakeAddressWlan:
        """Stub for a Wi-Fi network address."""

        class FakeFamily:
            """Stub for the address family enum."""

            name = "AF_INET"

        family = FakeFamily()
        address = "10.0.0.5"

    # NOTE FOR STUDENTS: The lines below use named functions instead of
    # common lambda expressions.
    def fake_net_if_addrs():
        return {"eth0": [FakeAddress()], "wlan0": [FakeAddressWlan()]}

    def fake_net_io_counters(pernic=True):
        return {
            "eth0": FakeIOCounters(3000, 4000),
            "wlan0": FakeIOCounters(500, 750),
        }

    monkeypatch.setattr("psutil.net_if_addrs", fake_net_if_addrs)
    monkeypatch.setattr("psutil.net_io_counters", fake_net_io_counters)

    monitor = Monitor()

    # Act: Retrieve the metrics report
    report = monitor.metrics

    # Assert: Verify both interfaces are present with correct values
    assert len(report.network) == 2

    names = {dev.name for dev in report.network}
    assert names == {"eth0", "wlan0"}

    eth0 = next(dev for dev in report.network if dev.name == "eth0")
    assert "192.168.1.2" in eth0.ips

    wlan0 = next(dev for dev in report.network if dev.name == "wlan0")
    assert "10.0.0.5" in wlan0.ips
