"""Shared test setup: one local Spark session (with Delta Lake) for all tests.

Starting Spark takes a few seconds, so we start it once and share it.
The first run downloads the Delta Lake add-on, so you need an internet connection.
"""

import sys
from pathlib import Path

import pytest

# Let the tests import our code from src/ without installing it
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture(scope="session")  # "session" = create once, share with every test
def spark(tmp_path_factory):
    """One local Spark session with Delta Lake, shared by every test."""
    from delta import configure_spark_with_delta_pip
    from pyspark.sql import SparkSession

    builder = (
        SparkSession.builder.master("local[2]")  # run on this computer with 2 cores
        .appName("nhs-rx-tests")
        .config("spark.sql.shuffle.partitions", "2")  # tiny data -> few partitions = faster
        .config("spark.ui.enabled", "false")
        # A throwaway folder for test tables
        .config("spark.sql.warehouse.dir", str(tmp_path_factory.mktemp("warehouse")))
        # Switch on Delta Lake
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog"
        )
    )
    session = configure_spark_with_delta_pip(builder).getOrCreate()
    session.sparkContext.setLogLevel("ERROR")  # hide Spark's noisy logs
    yield session  # the tests run here
    session.stop()  # clean up after the last test
