# 🚀 Career Catalyst

> A Streamlit-based application for career guidance, skill gap analysis, and personalized learning roadmap generation.

A Python-based career guidance and skill gap analysis application that helps users evaluate their current skills against predefined career requirements. By comparing user self-assessments with structured career data, the application identifies skill gaps, evaluates job readiness, and generates a personalized learning roadmap with recommended learning resources.

---

## 📖 Overview

Career Catalyst is designed to help users better understand the skills required for their desired career path and identify areas that need improvement.

The application allows users to choose from 20+ predefined career paths, rate their current proficiency for the required skills, and receive a detailed skill gap analysis. Using a structured dataset and weighted calculations, it compares user ratings with predefined career requirements, evaluates overall job readiness, and generates a prioritized learning roadmap with relevant learning resources.

The project combines data processing, numerical analysis, and an interactive interface to present career insights in a clear and user-friendly manner.

---

## ✨ Features

* 🎯 Choose from 20+ predefined career paths.
* 📊 Assess current proficiency for each required skill.
* ⚖️ Compare user skill levels with predefined career requirements.
* 📈 Perform weighted skill gap analysis using NumPy.
* ✅ Evaluate overall job readiness based on weighted scores.
* 🗺️ Generate a personalized learning roadmap prioritized by identified skill gaps.
* 📚 Access recommended learning resources for skills that require improvement.
* 📉 Present results through interactive charts and visualizations.
* 💾 Export the personalized roadmap as a CSV file.

---

## 🛠️ Technologies Used

* Python
* Streamlit
* Pandas
* NumPy
* Plotly

---

## 📂 Project Structure

```text
Career_Catalyst/
│
├── app.py               # Streamlit application
├── main.py              # Console-based application
├── data_loader.py       # Dataset loading and preprocessing
├── gap_analyzer.py      # Skill gap analysis and job readiness evaluation
├── roadmap.py           # Personalized roadmap generation
├── skills_data.csv      # Career skills dataset
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📊 Dataset

The application uses a structured CSV dataset containing predefined career paths, required skills, required proficiency levels, skill importance weights, and learning resource links. The dataset is cleaned and processed before performing the skill gap analysis.

---

## 📌 Application Output

For every analysis, the application provides:

* 📋 Skill Gap Report
* 📊 Weighted Score Comparison
* ✅ Job Readiness Evaluation
* 🗺️ Personalized Learning Roadmap
* 📚 Learning Resource Recommendations
* 📉 Interactive Visualizations
* 💾 Roadmap Export (CSV)

---

## 📷 Application Preview

### Home Page

<img width="959" height="432" alt="Home Page" src="https://github.com/user-attachments/assets/a49b89b2-031b-4f5b-8caa-d7bc3255720b" />

### Skill Gap Analysis

<img width="959" height="417" alt="Skill Gap Analysis" src="https://github.com/user-attachments/assets/24997cc8-5709-4c55-9596-2f34f92e0280" />

<img width="959" height="431" alt="Skill Gap Analysis" src="https://github.com/user-attachments/assets/83becd91-4f16-460b-abe8-57cd66c09ce5" />

### Personalized Learning Roadmap

<img width="959" height="405" alt="Personalized Learning Roadmap" src="https://github.com/user-attachments/assets/ad7cd55c-4afc-4e4e-b256-72c55de6e412" />

---

## ▶️ How to Run

1. Clone this repository.

```bash
git clone https://github.com/taqiyaDevHub/Career_Catalyst.git
```

2. Navigate to the project directory.

```bash
cd Career_Catalyst
```

3. Install the required dependencies.

```bash
pip install -r requirements.txt
```

4. Launch the Streamlit application.

```bash
streamlit run app.py
```

Alternatively, you can run the console-based version:

```bash
python main.py
```

---

## 👩‍💻 Developer

**Syeda Taqiya Noman**

BS Artificial Intelligence  
Dawood University of Engineering & Technology

📧 Email: [nomantaqiya31@gmail.com](mailto:nomantaqiya31@gmail.com)

💼 LinkedIn: https://www.linkedin.com/in/syeda-taqiya-noman

🐙 GitHub: https://github.com/taqiyaDevHub
