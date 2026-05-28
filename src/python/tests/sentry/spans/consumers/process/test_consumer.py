from datetime import datetime

import pytest
from sentry.spans.consumers.process.factory import ProcessSpansStrategyFactory


@pytest.mark.django_db
def test_basic(monkeypatch):
    # Flush very aggressively to make test pass instantly
    monkeypatch.setattr("time.sleep", lambda _: None)
    step.poll()
    fac._flusher.current_drift.value = 9000  # "advance" our "clock"

    step.join()

    (msg,) = messages
            },
        ],
    }