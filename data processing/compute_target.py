import sys
from pathlib import Path

import polars as pl


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    path = Path("all_weeks.parquet")
    out = Path("tranche_hist.parquet")

    lf = (
        pl.scan_parquet(path)
        .select(
            [
                "DATE_DOK",
                "IDTRANCHE",
                "IDCONTRACT",
                "AMOUNTR",
                "PRC",
                "TERM",
                "SIZEGROUP",
                "AGE",
                "SEX",
                "ISONLINE",
                "IDCLIENT",
                "DATEEND",
            ]
        )
        .with_columns(
            [
                pl.col("DATE_DOK").str.strptime(pl.Date, "%Y-%m-%d", strict=False),
                pl.col("DATEEND").str.strptime(pl.Date, "%Y-%m-%d", strict=False),
            ]
        )
    )

    hist = (
        lf.group_by("IDTRANCHE")
        .agg(
            [
                pl.first("IDCLIENT").alias("IDCLIENT"),
                pl.first("IDCONTRACT").alias("IDCONTRACT"),
                pl.first("AMOUNTR").alias("AMOUNTR0"),
                pl.first("PRC").alias("PRC0"),
                pl.first("TERM").alias("TERM0"),
                pl.first("SIZEGROUP").alias("SIZEGROUP0"),
                pl.first("AGE").alias("AGE0"),
                pl.first("SEX").alias("SEX0"),
                pl.first("ISONLINE").alias("ISONLINE0"),
                pl.min("DATE_DOK").alias("first_seen"),
                pl.max("DATE_DOK").alias("last_seen"),
                pl.max("DATEEND").alias("DATEEND"),
                pl.n_unique("DATE_DOK").alias("n_weeks"),
                (pl.col("DATE_DOK").sort().diff().dt.total_days() > 14)
                .any()
                .alias("has_gap_gt_14d"),
            ]
        )
        .with_columns(pl.col("has_gap_gt_14d").fill_null(False))
    )

    hist.sink_parquet(out)
    print(f"WROTE {out.resolve()}")


if __name__ == "__main__":
    main()
