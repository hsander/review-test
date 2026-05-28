    options = [
        click.Option(
            ["--mode", "mode"],
            type=click.Choice(["serial", "parallel", "batched-parallel"]),
            default="serial",
            help="The mode to process results in. Parallel uses multithreading.",
        ),
            ["--max-workers", "max_workers"],
            type=int,
            default=None,
            help="The maximum number of threads to spawn in parallel mode.",
        ),
        click.Option(["--processes", "num_processes"], default=1, type=int),
        click.Option(["--input-block-size"], type=int, default=None),