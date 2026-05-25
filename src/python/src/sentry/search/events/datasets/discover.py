                    default_result_type="integer",
                    private=True,
                ),
                SnQLFunction(
                    "upsampled_count",
                    required_args=[],
                    snql_aggregate=lambda args, alias: Function(
                        "toInt64",
                        [Function("sum", [Function("ifNull", [Column("sample_weight"), 1])])],
                        alias,
                    ),
                    default_result_type="number",
                ),
            ]
        }
