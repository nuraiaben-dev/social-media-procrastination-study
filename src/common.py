"""Shared helpers used by the analysis and the derivation benchmark."""

import pandas as pd


def encode_ordinal(series: pd.Series, mapping: dict) -> pd.Series:
    """Translate answer labels into ordinal codes (1 = lowest category).

    The input must already be validated: every label is a key of `mapping`.
    Returns an int64 series with the same index as the input.
    """
    return series.map(mapping).astype("int64")


def frequent_flag(codes: pd.Series, cfg: dict) -> pd.Series:
    """1 when the answer is 'frequent' (code >= frequent_threshold), else 0.

    With the frequency scale (Rarely=1 ... Always=4) and the default
    threshold 3, "frequent" means *Often* or *Always*.
    """
    thr = cfg["analysis"]["frequent_threshold"]
    return (codes >= thr).astype("int64")
