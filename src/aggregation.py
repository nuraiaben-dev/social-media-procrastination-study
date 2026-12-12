import pandas as pd

from common import encode_ordinal, frequent_flag


def derive_respondent_level_proposed(df, cfg):
    """Derive the respondent-level variables in one pass.

    Builds the output table from a single dictionary of coded columns
    instead of one frame per variable followed by merges. The result must
    equal analyze.derive_respondent_level.
    """
    col = cfg["columns"]
    scales = cfg["scales"]
    items = cfg["items"]

    def code(key):
        column = col[key]
        return encode_ordinal(df[column], scales[items[column]]).reset_index(drop=True)

    result = pd.DataFrame({
        col["id"]: df[col["id"]].reset_index(drop=True),
        "X": code("hours"),
        "P": code("procrastination"),
        "S": code("study_use"),
        "N": code("notifications"),
        "Y": code("academic_impact"),
        "C": code("checking"),
    })
    result["R"] = frequent_flag(result["Y"], cfg)
    return result
