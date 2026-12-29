from __future__ import annotations

import runpy
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

from app_agent_helpers import ROOT


class _QuerySet(list):
    def first(self):
        return self[0] if self else None

    def order_by(self, _field):
        return self


class _Manager:
    def __init__(self, records):
        self.records = records

    def filter(self, **criteria):
        return _QuerySet(
            record
            for record in self.records
            if all(getattr(record, key) == value for key, value in criteria.items())
        )

    def get_or_create(self, *, name, defaults):
        existing = self.filter(name=name).first()
        if existing is not None:
            return existing, False
        created = _ScheduledJob(name=name, **defaults)
        self.records.append(created)
        return created, True


class _ScheduledJob:
    def __init__(self, **values):
        self.__dict__.update(values)
        self.save_count = 0

    def save(self):
        self.save_count += 1


def _module(name, **attributes):
    module = types.ModuleType(name)
    module.__dict__.update(attributes)
    return module


def test_existing_discovery_job_updates_once_then_stays_unchanged(monkeypatch, capsys):
    script = ROOT / "roles/nautobot/files/schedule_discovery.py"
    job = types.SimpleNamespace(name="Sync Devices From Network", enabled=True, class_path="jobs.DeviceSync")
    group = types.SimpleNamespace(name="device-onboarding", pk="group-id")
    location = types.SimpleNamespace(name="test-location", pk="location-id")
    user = types.SimpleNamespace(pk=12, is_superuser=True)
    active = types.SimpleNamespace(name="Active", pk="active-id")
    original_start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    existing = _ScheduledJob(
        name="discovery-sync-devices-daily",
        job_model=types.SimpleNamespace(name="old-job"),
        task="jobs.OldSync",
        interval="old-interval",
        crontab="0 0 * * *",
        user=types.SimpleNamespace(pk=99),
        start_time=original_start,
        enabled=False,
        kwargs={"ip_addresses": "192.0.2.1"},
    )

    managers = {
        "Job": _Manager([job]),
        "ScheduledJob": _Manager([existing]),
        "SecretsGroup": _Manager([group]),
        "Location": _Manager([location]),
        "Status": _Manager([active]),
    }
    user_model = types.SimpleNamespace(objects=_Manager([user]))

    django = _module("django", __path__=[])
    django_contrib = _module("django.contrib", __path__=[])
    django_auth = _module("django.contrib.auth", get_user_model=lambda: user_model)
    django_utils = _module("django.utils", __path__=[])
    django_timezone = _module("django.utils.timezone", now=lambda: original_start)
    django.contrib = django_contrib
    django_contrib.auth = django_auth
    django.utils = django_utils
    django_utils.timezone = django_timezone

    nautobot = _module("nautobot", __path__=[])
    nautobot_dcim = _module("nautobot.dcim", __path__=[])
    nautobot_dcim_models = _module("nautobot.dcim.models", Location=types.SimpleNamespace(objects=managers["Location"]))
    nautobot_extras = _module("nautobot.extras", __path__=[])
    nautobot_choices = _module("nautobot.extras.choices", JobExecutionType=types.SimpleNamespace(TYPE_CUSTOM="custom"))
    nautobot_models = _module(
        "nautobot.extras.models",
        Job=types.SimpleNamespace(objects=managers["Job"]),
        ScheduledJob=types.SimpleNamespace(objects=managers["ScheduledJob"]),
        SecretsGroup=types.SimpleNamespace(objects=managers["SecretsGroup"]),
        Status=types.SimpleNamespace(objects=managers["Status"]),
    )
    nautobot.dcim = nautobot_dcim
    nautobot_dcim.models = nautobot_dcim_models
    nautobot.extras = nautobot_extras
    nautobot_extras.choices = nautobot_choices
    nautobot_extras.models = nautobot_models

    for name, module in (
        ("django", django),
        ("django.contrib", django_contrib),
        ("django.contrib.auth", django_auth),
        ("django.utils", django_utils),
        ("django.utils.timezone", django_timezone),
        ("nautobot", nautobot),
        ("nautobot.dcim", nautobot_dcim),
        ("nautobot.dcim.models", nautobot_dcim_models),
        ("nautobot.extras", nautobot_extras),
        ("nautobot.extras.choices", nautobot_choices),
        ("nautobot.extras.models", nautobot_models),
    ):
        monkeypatch.setitem(sys.modules, name, module)

    monkeypatch.setenv("NAUTOBOT_ONBOARD_TARGETS", "192.0.2.0/24")
    monkeypatch.setenv("NAUTOBOT_ONBOARD_PLATFORM", "fixture-platform")
    monkeypatch.setenv("NAUTOBOT_ONBOARD_LOCATION", "test-location")
    monkeypatch.setenv("NAUTOBOT_ONBOARD_PORT", "2222")
    monkeypatch.setenv("NAUTOBOT_DISCOVERY_SCHEDULE_HOUR", "6")
    monkeypatch.setenv("NAUTOBOT_DISCOVERY_SCHEDULE_MINUTE", "17")

    runpy.run_path(Path(script), run_name="__main__")
    assert capsys.readouterr().out.splitlines() == ["DISCOVERY_SCHEDULED"]
    expected = {
        "job_model": job,
        "task": job.class_path,
        "interval": "custom",
        "crontab": "17 6 * * *",
        "user": user,
        "enabled": True,
        "kwargs": {
            "location": "location-id",
            "ip_addresses": "192.0.2.0/24",
            "port": 2222,
            "timeout": 30,
            "secrets_group": "group-id",
            "platform": "fixture-platform",
            "device_role": None,
            "device_status": "active-id",
            "interface_status": "active-id",
            "ip_address_status": "active-id",
            "namespace": None,
            "set_mgmt_only": True,
            "update_devices_without_primary_ip": False,
        },
    }
    assert {key: getattr(existing, key) for key in expected} == expected
    assert existing.start_time == original_start
    assert existing.save_count == 1

    snapshot = {key: getattr(existing, key) for key in expected}
    runpy.run_path(Path(script), run_name="__main__")
    assert capsys.readouterr().out.splitlines() == ["DISCOVERY_EXISTS"]

    assert {key: getattr(existing, key) for key in expected} == snapshot
    assert existing.start_time == original_start
    assert existing.save_count == 1
