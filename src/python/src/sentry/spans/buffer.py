    parent_span_id: str | None
    project_id: int
    payload: bytes
    is_segment_span: bool = False

    def effective_parent_id(self):
            with self.client.pipeline(transaction=False) as p:
                for (project_and_trace, parent_span_id), subsegment in trees.items():
                    set_key = f"span-buf:s:{{{project_and_trace}}}:{parent_span_id}"
                    p.sadd(set_key, *[span.payload for span in subsegment])

                p.execute()

            with self.client.pipeline(transaction=False) as p:
                current_keys = []
                for key, cursor in cursors.items():
                    p.sscan(key, cursor=cursor, count=self.segment_page_size)
                    current_keys.append(key)

                results = p.execute()

            for key, (cursor, spans) in zip(current_keys, results):
                sizes[key] += sum(len(span) for span in spans)
                if sizes[key] > self.max_segment_bytes:
                    metrics.incr("spans.buffer.flush_segments.segment_size_exceeded")
                    logger.error("Skipping too large segment, byte size %s", sizes[key])
                    del cursors[key]
                    continue

                payloads[key].extend(spans)
                if len(payloads[key]) > self.max_segment_spans:
                    metrics.incr("spans.buffer.flush_segments.segment_span_count_exceeded")
                    logger.error("Skipping too large segment, span count %s", len(payloads[key]))

                    del payloads[key]
                    del cursors[key]
                    continue

                if cursor == 0:
                    del cursors[key]
                else: