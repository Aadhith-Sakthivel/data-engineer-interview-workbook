"""Local Spark session with Delta Lake, used by the sp*.py
examples. Not printed in the book."""
import glob, os, tempfile
import pyspark
from pyspark.sql import SparkSession

def _jars():
    """Cached Delta jars matching this Spark's Scala version,
    passed directly so no dependency resolution is printed."""
    major = pyspark.__version__.split(".")[0]
    root = os.path.expanduser(
        "~/.ivy2/jars" if major == "3" else "~/.ivy2.5.2/jars")
    return ",".join(sorted(glob.glob(root + "/*.jar")))

def session():
    b = (SparkSession.builder.master("local[1]")
         .config("spark.ui.enabled", "false")
         .config("spark.ui.showConsoleProgress", "false")
         .config("spark.sql.extensions",
                 "io.delta.sql.DeltaSparkSessionExtension")
         .config("spark.sql.catalog.spark_catalog",
                 "org.apache.spark.sql.delta.catalog.DeltaCatalog")
         .config("spark.sql.session.timeZone", "UTC")
         .config("spark.sql.warehouse.dir", tempfile.mkdtemp())
         .config("spark.jars", _jars()))
    spark = b.getOrCreate()
    spark.sparkContext.setLogLevel("OFF")
    return spark
