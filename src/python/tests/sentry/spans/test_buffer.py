                    span_id="a" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"d" * 16),
                    span_id="d" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"c" * 16),
                    span_id="c" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"b" * 16),
                    parent_span_id=None,
                    is_segment_span=True,
                    project_id=1,
                ),
            ]
        )
                    span_id="d" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                _SplitBatch(),
                Span(
                    span_id="b" * 16,
                    parent_span_id="a" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"a" * 16),
                    parent_span_id=None,
                    is_segment_span=True,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"c" * 16),
                    span_id="c" * 16,
                    parent_span_id="a" * 16,
                    project_id=1,
                ),
            ]
        )
                    span_id="e" * 16,
                    parent_span_id="d" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"d" * 16),
                    span_id="d" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"b" * 16),
                    span_id="b" * 16,
                    parent_span_id="c" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"c" * 16),
                    span_id="c" * 16,
                    parent_span_id="a" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"a" * 16),
                    parent_span_id=None,
                    is_segment_span=True,
                    project_id=1,
                ),
            ]
        )
                    span_id="c" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"d" * 16),
                    span_id="d" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"e" * 16),
                    span_id="e" * 16,
                    parent_span_id="b" * 16,
                    project_id=1,
                ),
                Span(
                    payload=_payload(b"b" * 16),
                    parent_span_id=None,
                    is_segment_span=True,
                    project_id=2,
                ),
            ]
        )
                parent_span_id="d" * 16,
                project_id=1,
                is_segment_span=True,
            ),
            Span(
                payload=_payload(b"d" * 16),
                span_id="d" * 16,
                parent_span_id="b" * 16,
                project_id=1,
            ),
            Span(
                payload=_payload(b"e" * 16),
                span_id="e" * 16,
                parent_span_id="b" * 16,
                project_id=1,
            ),
            Span(
                payload=_payload(b"b" * 16),
                parent_span_id=None,
                is_segment_span=True,
                project_id=2,
            ),
        ]
    ),
            parent_span_id=None,
            project_id=1,
            is_segment_span=True,
        )
    ]
