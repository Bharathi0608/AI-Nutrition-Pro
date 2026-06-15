# 🥗 AI Nutrition Pro

AI Nutrition Pro is an intelligent nutrition tracking and dietary guidance application built with Python and Streamlit. The platform helps users log meals, analyze nutritional intake, monitor macro goals, and receive personalized AI-powered nutrition recommendations.

---

## 🚀 Features

### 📊 Daily Nutrition Dashboard

* Track daily meals and food intake
* Monitor calorie consumption
* View protein, carbohydrate, fat, and fiber progress
* Goal-based nutrition tracking

### 🍎 Smart Meal Logging

* Log foods with quantity and meal category
* Breakfast, Lunch, Dinner, and Snacks support
* Automatic nutrition estimation

### 🤖 AI-Powered Nutrition Insights

* Personalized daily nutrition analysis
* Food-specific recommendations
* Nutritional gap identification
* Practical dietary guidance

### 📈 Macro Tracking

* Protein monitoring
* Carbohydrate tracking
* Fat analysis
* Fiber intake tracking

### 📉 Data Visualization

* Macro distribution charts
* Daily nutrition summaries
* Progress monitoring dashboard

### 📝 Meal Analysis

* Detailed nutrition breakdown
* Category-wise meal organization
* Nutritional facts and insights

---

## 🛠️ Tech Stack

### Frontend

* Streamlit

### Backend

* Python

### Data Processing

* Pandas
* Nutrition datasets

### AI Components

* LLM-based nutrition analysis
* Personalized recommendation engine

---

## 📂 Project Structure

```text
AI-Nutrition-Pro/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── screenshots/
│       ├── dashboard-overview.jpeg
│       ├── nutrition-insights.jpeg
│       ├── personalized-recommendations.jpeg
│       └── meal-analysis-details.jpeg
│
├── config/
│   └── config.yaml
│
├── data/
│   └── nutrition_facts.txt
│
├── logs/
│   ├── app.log
│   ├── streamlit-8503.err.log
│   └── streamlit-8503.out.log
│
├── src/
│   ├── ai_agent.py
│   ├── ai_model.py
│   └── main.py
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/Bharathi0608/AI-Nutrition-Pro.git
cd AI-Nutrition-Pro
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key_here
```

### Run Application

```bash
streamlit run app.py
```

Application will be available at:

```text
http://localhost:8501
```

---

## 🔄 Application Workflow

```text
User Logs Food
        │
        ▼
Nutrition Data Processing
        │
        ▼
Macro & Calorie Calculation
        │
        ▼
AI Nutrition Analysis
        │
        ▼
Personalized Recommendations
        │
        ▼
Dashboard Visualization
```

---

## 📸 Application Screenshots

### Dashboard Overview

![Dashboard](assets/screenshots/dashboard-overview.jpeg)

### AI Nutrition Insights

![Insights](assets/screenshots/nutrition-insights.jpeg)

### Personalized Recommendations

![Recommendations](assets/screenshots/personalized-recommendations.jpeg)

### Meal Analysis Details

![Meal Analysis](assets/screenshots/meal-analysis-details.jpeg)

---

## 🎯 Key Functionalities

* Daily meal tracking
* Calorie monitoring
* Macro nutrient analysis
* AI-powered dietary guidance
* Progress visualization
* Meal history management

---

## 👨‍💻 Author

**Bharathi S**

GitHub: https://github.com/Bharathi0608

---

## 📜 License

This project is developed for educational, learning, and portfolio purposes.
