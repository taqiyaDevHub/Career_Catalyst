from data_loader import load_skills_data, get_available_careers, get_skills_for_career
from gap_analyzer import TechCareerPath, GapAnalyzer
from roadmap import RoadmapGenerator

def print_banner():
    print("\n" + "=" * 60)
    print("        🚀  CAREER CATALYST — Skill Gap Dashboard")
    print("        Your personal, data-driven career advisor")
    print("=" * 60 + "\n")

def choose_career(careers):
    """
    Displays a numbered menu and returns the user's chosen career name.

    Args:
        careers (list[str]): Available career path names.

    Returns:
        str: Chosen career name.
    """
    print("  Available Career Paths:\n")
    for i, name in enumerate(careers, 1):
        print(f"    {i:>2}. {name}")

    while True:
        try:
            choice = int(input("\n  Enter the number of your target career: "))
            if 1 <= choice <= len(careers):
                return careers[choice - 1]
            print(f"  ↳ Please enter a number between 1 and {len(careers)}.")
        except ValueError:
            print("  ↳ Invalid input — please enter a whole number.")

def collect_user_ratings(skill_names):
    """
    Prompts the user to self-rate each skill on a 1–5 scale.

    Args:
        skill_names (list[str]): Skills to rate.

    Returns:
        dict: { skill_name: rating }   (Lab 4 – Dictionary)
    """
    print("\n  Rate your current proficiency for each skill.")
    print("  Scale:  1 = Beginner   3 = Intermediate   5 = Expert\n")

    user_scores = {}
    for skill in skill_names:
        while True:
            try:
                rating = int(input(f"  {skill:<28} (1–5): "))
                if 1 <= rating <= 5:
                    user_scores[skill] = rating
                    break
                print("    ↳ Please enter a value between 1 and 5.")
            except ValueError:
                print("    ↳ Invalid input — please enter a whole number.")

    return user_scores

def ask_export(generator, gap_summary):
    """Offers to export the roadmap to a CSV file."""
    answer = input("  Export your roadmap to a CSV file? (y/n): ").strip().lower()
    if answer == "y":
        filename = input("  Filename (press Enter for 'my_roadmap.csv'): ").strip()
        if not filename:
            filename = "my_roadmap.csv"
        if not filename.endswith(".csv"):
            filename += ".csv"
        generator.export_to_csv(gap_summary, filename)

def run():
    print_banner()

    # Step 1 — Load dataset
    df = load_skills_data()
    if df is None:
        return

    # Step 2 — Career selection
    careers       = get_available_careers(df)
    chosen_career = choose_career(careers)
    print(f"\n  Great! Analyzing requirements for: {chosen_career}\n")

    # Step 3 — Filter skills for chosen career
    career_df = get_skills_for_career(df, chosen_career)

    # Step 4 — Build CareerPath object
    career = TechCareerPath(chosen_career, career_df)
    career.display_requirements()

    # Step 5 — Collect self-ratings
    user_scores = collect_user_ratings(career.skill_names)

    # Step 6 — Calculate skill gap
    analyzer    = GapAnalyzer(career)
    gap_summary = analyzer.get_gap_summary(user_scores)
    analyzer.print_gap_report(user_scores)

    # Step 7 — Job-readiness verdict
    if career.is_job_ready(user_scores):
        print("  🎉 Result: You are JOB-READY! Your weighted score meets the requirement.\n")
    else:
        print("  📚 Result: Not yet job-ready — follow the roadmap below to close the gap.\n")

    # Step 8 — Generate and display roadmap
    generator = RoadmapGenerator(career_df)
    generator.print_roadmap(gap_summary)

    # Step 9 — Optional CSV export
    ask_export(generator, gap_summary)

    print("  Thanks for using Career Catalyst. Keep learning! 🚀\n")

if __name__ == "__main__":
    run()
