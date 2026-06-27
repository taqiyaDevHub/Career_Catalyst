import pandas as pd

def load_skills_data(filepath="skills_data.csv"):
    """
    Loads skills_data.csv into a clean Pandas DataFrame.
    Drops blank rows (the empty separator lines in the CSV).

    Args:
        filepath (str): Path to the CSV file.

    Returns:
        pd.DataFrame: Cleaned dataset, or None if loading fails.
    """
    try:
        df = pd.read_csv(filepath)

        df.columns = df.columns.str.strip()

        df.dropna(how="all", inplace=True)

        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].str.strip()

        df["required_level"] = pd.to_numeric(df["required_level"], errors="coerce")
        df["weight"]         = pd.to_numeric(df["weight"],         errors="coerce")

        df.dropna(subset=["career", "skill"], inplace=True)
        df.reset_index(drop=True, inplace=True)

        print(f"[✓] Data loaded successfully — {len(df)} skills across "
              f"{df['career'].nunique()} career paths.\n")
        return df

    except FileNotFoundError:
        print(f"[✗] Error: '{filepath}' not found. Make sure it's in the same folder.")
        return None

def get_available_careers(df):
    """
    Returns a sorted list of all unique career paths.

    Args:
        df (pd.DataFrame): Full dataset.

    Returns:
        list[str]: Unique career names.
    """
    return sorted(df["career"].unique().tolist())

def get_skills_for_career(df, career_name):
    """
    Filters the dataset to rows for a single career path.

    Args:
        df (pd.DataFrame): Full dataset.
        career_name (str): e.g. "AI Engineer"

    Returns:
        pd.DataFrame: Rows for that career, index reset.
    """
    filtered = df[df["career"] == career_name].reset_index(drop=True)
    return filtered

if __name__ == "__main__":
    data = load_skills_data()

    if data is not None:
        careers = get_available_careers(data)
        print("Available career paths:")
        for i, c in enumerate(careers, 1):
            print(f"  {i:>2}. {c}")

        print()
        sample = careers[0]
        skills_df = get_skills_for_career(data, sample)
        print(f"Skills required for '{sample}':")
        print(skills_df[["skill", "required_level", "weight", "resource"]].to_string(index=False))