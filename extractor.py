def extract_medicines(text, df):
    meds = []
    df.columns = df.columns.str.strip().str.lower()

    for med in df["medicine"]:

        if med.lower() in text.lower():
            meds.append(med)
    return meds
