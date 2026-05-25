import zipfile
from base64 import b64encode
from binascii import hexlify
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from enum import Enum
from hashlib import sha1
    return orjson.dumps(manifest).decode()


# TODO(dcramer): consider moving to something more scalable like factoryboy
class Factories:
    @staticmethod
            assert not errors, errors

        normalized_data = manager.get_data()
        event = None

        # When fingerprint is present on transaction, inject performance problems