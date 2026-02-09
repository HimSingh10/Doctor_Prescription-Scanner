def find_alternatives(meds, df):
    """
    For each detected medicine:
    - find its chemical
    - return alternatives with same chemical
    """

    result = {}

    # normalize ONCE (safe copy, no mutation)
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()
    df["medicine"] = df["medicine"].astype(str).str.strip().str.lower()
    df["chemical"] = df["chemical"].astype(str).str.strip().str.lower()

    for med in meds:

        med_clean = str(med).strip().lower()

        row = df[df["medicine"] == med_clean]

        if row.empty:
            result[med] = {
                "chemical": None,
                "alternatives": []
            }
            continue

        chemical = row.iloc[0]["chemical"]

        # remove same medicine from alternatives
        alts = (
            df[df["chemical"] == chemical]["medicine"]
            .tolist()
        )

        alts = [m for m in alts if m != med_clean]

        result[med] = {
            "chemical": chemical,
            "alternatives": alts
        }

    return result
