"""Reading BNF codes - the key to finding generic switches.

Every prescribed product has a 15-character BNF code, for example:

    0212000B0  BB  AB  AB
    |________| |_| |_| |_|
    chemical   product strength  generic-equivalent strength
    (9 chars)  (2)     (2)       (2)

* Characters 10-11 are the PRODUCT. "AA" always means the generic version.
  Anything else (e.g. "BB") is a branded product.
* Characters 14-15 tell us which generic strength the brand is equivalent to.

So the generic equivalent of a branded code is:
    chemical (1-9) + "AA" + equivalent (14-15) + equivalent (14-15)

e.g. branded 0212000B0BBABAB  ->  generic 0212000B0AAABAB
"""

GENERIC_PRODUCT = "AA"  # product code that always means "the generic version"


def is_generic(bnf_code: str) -> bool:
    return len(bnf_code) == 15 and bnf_code[9:11] == GENERIC_PRODUCT


def generic_equivalent(bnf_code: str) -> str | None:
    """Return the generic BNF code for a branded code, or None if it has no generic.

    Chapters 20-23 (dressings, appliances, devices) don't follow the generic
    convention, so they are skipped.
    """
    # Not a full 15-character product code, or chapter 20+ -> no generic exists
    if len(bnf_code) != 15 or bnf_code.startswith("2"):
        return None
    if is_generic(bnf_code):
        return bnf_code  # already generic
    equiv = bnf_code[13:15]  # characters 14-15 (Python counts from 0)
    # chemical + "AA" + equivelent strength, twice (strength and generic-equivalent slots)
    return bnf_code[:9] + GENERIC_PRODUCT + equiv + equiv


# --- The same rules written as Spark column expressions (fast on 18M rows) -------


def spark_generic_equivalent(col):
    """PySpark version of `generic_equivalent` - works on a whole column at once."""
    from pyspark.sql import functions as F

    # F.when(...).when(...).otherwise(...) works like if / elif / else, row by row.
    # Note: Spark's substring counts from 1, not 0 like Python.
    return (
        F.when((F.length(col) != 15) | col.startswith("2"), F.lit(None))  # no generic
        .when(F.substring(col, 10, 2) == GENERIC_PRODUCT, col)  # already generic
        .otherwise(  # branded -> build the generic code
            F.concat(
                F.substring(col, 1, 9),
                F.lit(GENERIC_PRODUCT),
                F.substring(col, 14, 2),
                F.substring(col, 14, 2),
            )
        )
    )


def spark_is_branded(col):
    """True when the row is a branded product that *could* have a generic."""
    from pyspark.sql import functions as F

    # & means AND, ~ means NOT: full code, not an appliance, and product is not "AA"
    return (
        (F.length(col) == 15) & ~col.startswith("2") & (F.substring(col, 10, 2) != GENERIC_PRODUCT)
    )
