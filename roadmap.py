import pandas as pd

class RoadmapGenerator:
    """
    Generates a step-by-step learning roadmap.
    Skills with the largest (weighted) gap appear first.
    Resources come directly from the 'resource' column in the CSV.
    """

    HIGH_PRIORITY_THRESHOLD = 2

    def __init__(self, skills_df):
        """
        Args:
            skills_df (pd.DataFrame): Career-filtered rows from the CSV.
        """
        self.skills_df = skills_df

        self.resource_map = (
            skills_df.set_index("skill")["resource"]
            .to_dict()
        )

    def generate(self, gap_summary):
        """
        Builds an ordered list of learning steps.
        Sorted by gap size (descending), then by weight (descending).

        Args:
            gap_summary (dict): Output of GapAnalyzer.get_gap_summary().

        Returns:
            list[dict]: Ordered roadmap steps.
        """

        skills_with_gap = [s for s in gap_summary["skills"] if s["gap"] > 0]

        skills_with_gap.sort(key=lambda x: (x["gap"], x["weight"]), reverse=True)

        steps = []
        for number, sk in enumerate(skills_with_gap, start=1):
            priority = (
                "🔴 High Priority"
                if sk["gap"] >= self.HIGH_PRIORITY_THRESHOLD
                else "🟡 Medium Priority"
            )

            steps.append({
                "step":         number,
                "skill":        sk["skill"],
                "your_level":   sk["user_level"],
                "target_level": sk["required_level"],
                "weight":       sk["weight"],
                "gap":          int(sk["gap"]),
                "priority":     priority,
                "resource":     self.resource_map.get(sk["skill"], "https://google.com"),
            })

        return steps

    def get_roadmap_dataframe(self, gap_summary):
        """
        Returns the roadmap as a Pandas DataFrame (Lab 6).

        Args:
            gap_summary (dict): Output of GapAnalyzer.get_gap_summary().

        Returns:
            pd.DataFrame: Roadmap table (empty if no gaps).
        """
        steps = self.generate(gap_summary)
        if not steps:
            return pd.DataFrame()
        return pd.DataFrame(steps)

    def print_roadmap(self, gap_summary):
        """Prints the roadmap in a readable format."""
        steps = self.generate(gap_summary)

        print(f"\n{'='*60}")
        print(f"  YOUR PERSONALIZED LEARNING ROADMAP")
        print(f"  Career Goal : {gap_summary['career']}")
        print(f"{'='*60}")

        if not steps:
            print("\n  🎉 You already meet all skill requirements!")
            print(f"{'='*60}\n")
            return

        print(f"  {len(steps)} skill(s) to work on — start from Step 1:\n")

        for s in steps:
            print(f"  ▶ Step {s['step']}  |  {s['priority']}  (weight: {s['weight']})")
            print(f"    Skill    : {s['skill']}")
            print(f"    Progress : Level {s['your_level']} → Level {s['target_level']}  "
                  f"(close gap by {s['gap']} point{'s' if s['gap'] > 1 else ''})")
            print(f"    Resource : {s['resource']}")
            print(f"    {'─'*54}")

        print(f"{'='*60}\n")

    def export_to_csv(self, gap_summary, output_path="my_roadmap.csv"):
        """
        Saves the roadmap DataFrame to a CSV file (Lab 6).

        Args:
            gap_summary (dict): Output of GapAnalyzer.get_gap_summary().
            output_path (str):  File path to save.
        """
        df = self.get_roadmap_dataframe(gap_summary)
        if df.empty:
            print("  No gaps to export — you're already job-ready!")
            return
        df.to_csv(output_path, index=False)
        print(f"  [✓] Roadmap exported to '{output_path}'")

if __name__ == "__main__":
    from data_loader import load_skills_data, get_skills_for_career
    from gap_analyzer import TechCareerPath, GapAnalyzer

    df        = load_skills_data()
    career_df = get_skills_for_career(df, "Data Scientist")
    career    = TechCareerPath("Data Scientist", career_df)

    user_scores = {
        "Python":             3,
        "Machine Learning":   2,
        "Statistics":         4,
        "Data Visualization": 1,
        "SQL":                3,
    }

    analyzer  = GapAnalyzer(career)
    summary   = analyzer.get_gap_summary(user_scores)

    generator = RoadmapGenerator(career_df)
    generator.print_roadmap(summary)
    generator.export_to_csv(summary, "my_roadmap.csv")
