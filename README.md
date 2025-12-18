# 📦 NexGen Inventory Optimization System

## 🌟 Introduction
The **NexGen Inventory Optimization System** is an AI-driven solution designed to tackle the critical challenge of inventory overstocking in supply chains. Excessive inventory ties up capital, increases holding costs, and reduces operational efficiency. This project utilizes advanced machine learning to predict demand, identify overstock risks, and simulate optimized inventory policies.

The system provides a comprehensive **Streamlit Dashboard** that empowers supply chain managers to visualize inventory health, explore SKU-level details, and take data-driven actions to reduce waste and improve profitability.

---

## 🛠 Tech Stack & Tools
This project is built using a robust Python ecosystem for data science and web development:

*   **Python**: The core programming language.
*   **Data Processing**:
    *   `pandas` & `numpy`: For high-performance data manipulation, cleaning, and aggregation.
*   **Machine Learning**:
    *   `XGBoost`: Used for both **Demand Forecasting** (Regression) and **Overstock Risk Classification**. It was chosen for its speed, performance on structured data, and ability to handle missing values.
    *   `scikit-learn`: For evaluation metrics (RMSE, MAPE, Accuracy) and data splitting.
*   **Web Application**:
    *   `Streamlit`: Framework for building the interactive data dashboard. It allows for rapid prototyping of ML apps with Python.
*   **Visualization**:
    *   `Matplotlib` & `Altair`: For generating dynamic charts and trends.

---

## 🚀 Solution Approach
The problem was approached in five distinct phases:

1.  **Data Preparation**:
    *   Raw data (Orders, Inventory, Delivery, Costs) was cleaned and merged.
    *   **Crucial Step**: Aggregated granular order data into a **Weekly Demand Time-Series** for every `Product_Category` and `Warehouse` combination.
    *   Derived key metrics like **Days of Inventory (DOI)** and **Excess Value**.

2.  **Exploratory Data Analysis (EDA)**:
    *   Analyzed demand patterns and identified that a significant portion of inventory had a DOI > 60 days, flagging it as "Overstock".

3.  **Feature Engineering**:
    *   Created lag features (previous week's demand), rolling averages, and volatility metrics to capture trends and seasonality for the ML models.

4.  **AI Modeling**:
    *   **Demand Forecaster**: An XGBoost Regressor predicts future weekly demand.
    *   **Risk Classifier**: An XGBoost Classifier flags items likely to have **Zero Sales** in the upcoming week.

5.  **Policy Simulation**:
    *   Developed a simulation engine to compare the **Baseline** (current state) vs. an **Optimized Policy** (using AI forecasts + Safety Stock).
    *   Calculated potential financial savings.

---

## 💻 Local Installation & Setup
To run this project on your local machine, follow these steps:

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-username/nexgen-inventory-system.git
    cd nexgen-inventory-system
    ```

2.  **Install Dependencies**:
    Ensure you have Python installed, then run:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**:
    Launch the dashboard using Streamlit:
    ```bash
    python -m streamlit run app.py
    ```
    The app will open in your default browser at `http://localhost:8501`.

---

## 🌐 Accessing the Live Deployment
The application is deployed on **Streamlit Cloud** and is accessible from anywhere.

🔗 **[Click Here to Open App](#)** *(Replace with your actual link)*

### ⚠️ Important Note: "App Sleeping"
Streamlit Cloud apps automatically go to "sleep" to save resources when not in use.

*   **If you see a screen saying "The app is sleeping"**:
    *   Look for a button that says **"Yes, get this app back up!"** or **"Wake App"**.
    *   **Click it** and wait for about 30-60 seconds.
    *   The app will boot up, reload the latest data, and be ready for use.

---

## 📊 Dashboard Modules
*   **Overview**: Executive summary of total inventory value and overstock capital.
*   **SKU Explorer**: Deep dive into specific products, showing demand history and stock status.
*   **Forecasts**: View AI-generated demand predictions for the next 4 weeks.
*   **Alerts**: prioritized list of high-risk items requiring immediate action (Transfers/Discounts).
*   **Simulation**: Interactive "What-If" analysis showing potential cost savings from optimization.
