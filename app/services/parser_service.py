from datetime import datetime
import xml.etree.ElementTree as ET


SUPPORTED_TIME_FORMATS = [
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S",
]


def _parse_timestamp(raw: str | None) -> datetime:
    if not raw:
        return datetime.utcnow()

    for fmt in SUPPORTED_TIME_FORMATS:
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue

    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        return datetime.utcnow()


def parse_events_from_xml(xml_content: str) -> list[dict]:
    """Parse XML payload and normalize event fields.

    Expected format is flexible; this parser accepts either:
    - <events><event .../></events>
    - Nested logs that include elements named 'event'.
    """
    root = ET.fromstring(xml_content)
    rows: list[dict] = []

    event_nodes = list(root.findall(".//event"))
    if root.tag == "event":
        event_nodes.insert(0, root)

    for node in event_nodes:
        serial_number = node.get("serial_number") or node.get("work_object") or node.findtext("serial_number")
        station = node.get("station") or node.findtext("station") or "UNKNOWN_STATION"

        rows.append(
            {
                "serial_number": serial_number or "UNKNOWN_SERIAL",
                "product_model": node.get("product_model") or node.findtext("product_model"),
                "software_version": node.get("software_version") or node.findtext("software_version"),
                "firmware_version": node.get("firmware_version") or node.findtext("firmware_version"),
                "timestamp": _parse_timestamp(node.get("timestamp") or node.findtext("timestamp")),
                "station": station,
                "operation": node.get("operation") or node.findtext("operation"),
                "event_type": node.get("event_type") or node.findtext("event_type"),
                "result_status": node.get("result_status") or node.findtext("result_status"),
                "error_code": node.get("error_code") or node.findtext("error_code"),
                "error_message": node.get("error_message") or node.findtext("error_message"),
            }
        )

    return rows
