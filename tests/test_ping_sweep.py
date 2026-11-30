"""
Regression tests for ping_sweep.

The tool must not pass --open: when no common ports are open, nmap omits the
<host> element entirely, so hosts that are up are reported as empty.
"""
from __future__ import annotations

import asyncio

import pytest

import main


def test_ping_sweep_does_not_use_open_flag(monkeypatch):
    captured = {}

    async def fake_arun(target, flags, **kwargs):
        captured["flags"] = flags
        return "{}"

    monkeypatch.setattr(main, "_arun", fake_arun)

    asyncio.run(main.ping_sweep("192.168.1.1"))

    flags = captured["flags"]
    assert "--open" not in flags, (
        "ping_sweep must not use --open: with no open ports nmap omits the <host> "
        "element and responsive hosts are lost"
    )
    assert "-sT" in flags
    assert "-Pn" in flags
    assert "--reason" in flags
    assert "22,80,443,445,3389" in flags or "-p" in flags
