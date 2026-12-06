"""Add this extension's endpoint to the FlightOS/BlueOS MAVLink router, so no one has to add it by hand."""

from __future__ import annotations

import json
import urllib.request

ENDPOINTS_URL = "http://127.0.0.1/ardupilot-manager/v1.0/endpoints/"
ENDPOINT_NAME = "Wingxtra Precision Landing"


def endpoint_place(listen_host: str) -> str:
    return "127.0.0.1" if listen_host in ("0.0.0.0", "") else listen_host


def register_endpoint(
    listen_host: str, listen_port: int, url: str = ENDPOINTS_URL, timeout: float = 10
) -> str:
    wanted = {
        "name": ENDPOINT_NAME,
        "owner": "wingxtra.precision-landing",
        "connection_type": "udpout",
        "place": endpoint_place(listen_host),
        "argument": int(listen_port),
        "persistent": True,
        "protected": False,
        "enabled": True,
        "overwrite_settings": False,
    }
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            endpoints = json.load(response)
        existing = next((e for e in endpoints if e.get("name") == ENDPOINT_NAME), None)
        if existing is not None:
            if all(
                existing.get(key) == wanted[key]
                for key in ("connection_type", "place", "argument", "enabled")
            ):
                return "ok"
            method = "PUT"
        else:
            method = "POST"
        request = urllib.request.Request(
            url,
            data=json.dumps([wanted]).encode(),
            headers={"Content-Type": "application/json"},
            method=method,
        )
        with urllib.request.urlopen(request, timeout=timeout):
            return "ok"
    except Exception as exc:  # The router API exists only on FlightOS/BlueOS.
        return f"unavailable ({type(exc).__name__}); add a UDP client endpoint to {wanted['place']}:{listen_port}"
