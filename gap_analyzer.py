import numpy as np

class CareerPath:
    """
    Base class representing a career path and its required skills.
    Stores requirements from the CSV and exposes NumPy vectors for analysis.
    """

    def __init__(self, name, skills_df):
        """
        Args:
            name (str): Career path name, e.g. 'AI Engineer'.
            skills_df (pd.DataFrame): Filtered rows for this career from the CSV.
        """
        self.name       = name
        self.skills_df  = skills_df
        self.skill_names     = skills_df["skill"].tolist()
        self.required_levels = dict(zip(skills_df["skill"], skills_df["required_level"]))
        self.weights         = dict(zip(skills_df["skill"], skills_df["weight"]))

    def get_required_vector(self):
        """Returns required proficiency levels as a NumPy array (Lab 5)."""
        return np.array([self.required_levels[s] for s in self.skill_names], dtype=float)

    def get_weight_vector(self):
        """Returns skill weights as a NumPy array (Lab 5)."""
        return np.array([self.weights[s] for s in self.skill_names], dtype=float)

    def display_requirements(self):
        """Prints a formatted skills requirement table."""
        print(f"\n── Requirements for: {self.name} ──")
        print(f"  {'Skill':<25} {'Required':>8}  {'Weight':>6}")
        print(f"  {'─'*25}  {'─'*8}  {'─'*6}")
        for skill in self.skill_names:
            lvl    = self.required_levels[skill]
            wt     = self.weights[skill]
            bar    = "█" * int(lvl) + "░" * (5 - int(lvl))
            print(f"  {skill:<25} [{bar}] {lvl}/5   {wt}")

class TechCareerPath(CareerPath):
    """
    Subclass of CareerPath for technology roles.
    Adds a weighted job-readiness check.
    """

    def is_job_ready(self, user_scores):
        """
        Checks if the user's weighted average meets the career's
        weighted average requirement.

        Args:
            user_scores (dict): { skill_name: user_rating }

        Returns:
            bool: True if weighted average score >= weighted average requirement.
        """
        user_vec     = np.array([user_scores.get(s, 0) for s in self.skill_names], dtype=float)
        required_vec = self.get_required_vector()
        weight_vec   = self.get_weight_vector()

        user_weighted     = np.average(user_vec,     weights=weight_vec)
        required_weighted = np.average(required_vec, weights=weight_vec)

        return user_weighted >= required_weighted

class GapAnalyzer:
    """
    Computes the skill gap and summary statistics using NumPy (Lab 5).
    Gap = required_level - user_level  (positive = needs improvement).
    Also produces a weighted gap to respect each skill's importance.
    """

    def __init__(self, career: CareerPath):
        """
        Args:
            career (CareerPath): A CareerPath (or subclass) instance.
        """
        self.career = career

    def _build_user_vector(self, user_scores):
        """Converts user_scores dict → NumPy array in skill_names order."""
        return np.array(
            [user_scores.get(s, 0) for s in self.career.skill_names],
            dtype=float
        )

    def calculate_gap(self, user_scores):
        """
        Calculates raw gap vector: required - user.

        Args:
            user_scores (dict): { skill_name: user_rating }

        Returns:
            np.ndarray: Gap per skill (negative values mean user exceeds requirement).
        """
        required = self.career.get_required_vector()
        user     = self._build_user_vector(user_scores)
        return required - user   # Lab 5 – NumPy vector subtraction

    def get_gap_summary(self, user_scores):
        """
        Produces a full structured summary of the gap analysis.

        Args:
            user_scores (dict): { skill_name: user_rating }

        Returns:
            dict: Per-skill breakdown + aggregate statistics.
        """
        gap_vector  = self.calculate_gap(user_scores)
        user_vector = self._build_user_vector(user_scores)
        req_vector  = self.career.get_required_vector()
        wt_vector   = self.career.get_weight_vector()

        skill_details = []
        for i, skill in enumerate(self.career.skill_names):
            gap = float(gap_vector[i])
            skill_details.append({
                "skill":          skill,
                "user_level":     int(user_vector[i]),
                "required_level": int(req_vector[i]),
                "weight":         float(wt_vector[i]),
                "gap":            max(0.0, gap),
                "status":         "Needs Work" if gap > 0 else "✓ Met"
            })

        positive_gaps = gap_vector[gap_vector > 0]

        summary = {
            "career":            self.career.name,
            "skills":            skill_details,
            "total_skills":      len(self.career.skill_names),
            "skills_on_track":   int(np.sum(gap_vector <= 0)),
            "skills_to_improve": int(np.sum(gap_vector > 0)),
            "avg_gap":           round(float(np.mean(positive_gaps)), 2) if len(positive_gaps) else 0.0,
            "max_gap":           round(float(np.max(positive_gaps)),  2) if len(positive_gaps) else 0.0,
            "user_weighted_avg": round(float(np.average(user_vector, weights=wt_vector)), 2),
            "req_weighted_avg":  round(float(np.average(req_vector,  weights=wt_vector)), 2),
        }
        return summary

    def print_gap_report(self, user_scores):
        """Prints a formatted gap report to the console."""
        s = self.get_gap_summary(user_scores)

        print(f"\n{'='*58}")
        print(f"  SKILL GAP REPORT — {s['career']}")
        print(f"{'='*58}")
        print(f"  Your Weighted Avg Score : {s['user_weighted_avg']}/5")
        print(f"  Required Weighted Avg   : {s['req_weighted_avg']}/5")
        print(f"  Skills On Track         : {s['skills_on_track']}/{s['total_skills']}")
        print(f"  Skills to Improve       : {s['skills_to_improve']}/{s['total_skills']}")

        print(f"\n  {'Skill':<25} {'You':>4} {'Need':>5} {'Wt':>5} {'Gap':>5}  Status")
        print(f"  {'─'*25}  {'─'*4}  {'─'*4}  {'─'*4}  {'─'*4}  {'─'*10}")

        for sk in s["skills"]:
            gap_disp = f"+{int(sk['gap'])}" if sk["gap"] > 0 else "  0"
            print(
                f"  {sk['skill']:<25} {sk['user_level']:>4} {sk['required_level']:>5} "
                f"{sk['weight']:>5}  {gap_disp:>4}  {sk['status']}"
            )

        print(f"{'='*58}\n")

# Main Program
if __name__ == "__main__":
    from data_loader import load_skills_data, get_skills_for_career

    df         = load_skills_data()
    career_df  = get_skills_for_career(df, "AI Engineer")
    career     = TechCareerPath("AI Engineer", career_df)

    career.display_requirements()

    # Lab 4 – user ratings stored in a dictionary
    user_scores = {
        "Python":          3,
        "Machine Learning":2,
        "Statistics":      4,
        "Deep Learning":   1,
        "Data Handling":   3,
    }

    analyzer = GapAnalyzer(career)
    analyzer.print_gap_report(user_scores)
    print(f"  Job Ready? → {career.is_job_ready(user_scores)}")