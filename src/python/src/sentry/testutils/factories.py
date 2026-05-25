import zipfile
from base64 import b64encode
from binascii import hexlify
from collections.abc import Mapping, MutableMapping, Sequence
from datetime import UTC, datetime
from enum import Enum
from hashlib import sha1
    return orjson.dumps(manifest).decode()


def _set_sample_rate_from_error_sampling(normalized_data: MutableMapping[str, Any]) -> None:
    """Set 'sample_rate' on normalized_data if contexts.error_sampling.client_sample_rate is present and valid."""
    client_sample_rate = None
    try:
        client_sample_rate = (
            normalized_data.get("contexts", {}).get("error_sampling", {}).get("client_sample_rate")
        )
    except Exception:
        pass
    if client_sample_rate:
        try:
            normalized_data["sample_rate"] = float(client_sample_rate)
        except Exception:
            pass


# TODO(dcramer): consider moving to something more scalable like factoryboy
class Factories:
    @staticmethod
            assert not errors, errors

        normalized_data = manager.get_data()

        _set_sample_rate_from_error_sampling(normalized_data)

        event = None

        # When fingerprint is present on transaction, inject performance problems