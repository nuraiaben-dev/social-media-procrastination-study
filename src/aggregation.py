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


def derive_respondent_level_tuned(df, cfg):
    """Tuned merge-based baseline: the same per-variable frames, but joined
    on the respondent ID used as an index.

    This keeps the structure of the baseline (one frame per variable) and
    only removes the cost of repeated column merges, so it answers the
    question whether the proposed one-pass method beats a reasonably
    optimised merge-based version. The result must equal
    analyze.derive_respondent_level.
    """
    col = cfg["columns"]
    scales = cfg["scales"]
    items = cfg["items"]
    id_col = col["id"]
    indexed = df.set_index(id_col)

    frames = []
    for name, key in (("X", "hours"), ("P", "procrastination"),
                      ("S", "study_use"), ("N", "notifications"),
                      ("Y", "academic_impact"), ("C", "checking")):
        column = col[key]
        frames.append(
            encode_ordinal(indexed[column], scales[items[column]]).rename(name)
        )

    result = frames[0].to_frame().join(frames[1:]).reset_index()
    result["R"] = frequent_flag(result["Y"], cfg)
    return result
