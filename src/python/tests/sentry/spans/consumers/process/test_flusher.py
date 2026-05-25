
    assert messages

    assert any(x.value for x in flusher.process_backpressure_since.values())