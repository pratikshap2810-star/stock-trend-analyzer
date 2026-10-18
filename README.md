\# 📈 Trendline — Stock Market Trend Analyzer \& Alert System



\*\*A Full-Stack Machine Learning Application for Stock Market Analysis, Next-Day Price Forecasting, and Automated Alerts\*\*



Trendline is a full-stack stock market analysis application that combines \*\*Python, FastAPI, React, technical indicators, and deep learning\*\* to analyze historical stock prices and forecast the next trading day's closing price using an LSTM neural network.



The application fetches historical market data, calculates technical indicators, visualizes market trends through an interactive dashboard, and supports configurable email alerts when prediction-based conditions are met.



The project also includes automated tests and Docker-based deployment to simplify development and execution.



\## ✨ Key Features



\- \*\*📊 Historical Stock Analysis:\*\* Fetch stock price history using Yahoo Finance data through `yfinance`.

\- \*\*📉 Technical Indicators:\*\* Calculate Smoothed Moving Average (SMMA), Relative Strength Index (RSI), and Moving Average Convergence Divergence (MACD).

\- \*\*🤖 LSTM Price Forecasting:\*\* Train a Long Short-Term Memory neural network to forecast the next trading day's closing price.

\- \*\*📈 Interactive Dashboard:\*\* Visualize historical prices, indicators, and prediction results using a React frontend.

\- \*\*🔔 Configurable Email Alerts:\*\* Define alert thresholds and email preferences, with SendGrid integration for notifications.

\- \*\*🗄️ Database Support:\*\* Store market data, predictions, and alert configurations using SQLite or MySQL.

\- \*\*🧪 Automated Testing:\*\* Use Pytest to test indicator calculations and API functionality.

\- \*\*🐳 Docker Support:\*\* Containerize the frontend and backend for consistent development and deployment.

\- \*\*⚡ REST API:\*\* Expose analysis, prediction, and alert functionality through FastAPI endpoints.



\## 🖥️ Application Workflow



```text

&#x20;                 USER

&#x20;                  |

&#x20;                  v

&#x20;         React + Vite Dashboard

&#x20;                  |

&#x20;                  v

&#x20;            FastAPI Backend

&#x20;                  |

&#x20;         +--------+---------+

&#x20;         |        |         |

&#x20;         v        v         v

&#x20;     yfinance  Technical    Database

&#x20;      Data     Indicators  SQLite/MySQL

&#x20;         |     SMMA/RSI/MACD

&#x20;         |        |

&#x20;         +--------+

&#x20;                  |

&#x20;                  v

&#x20;           LSTM Forecasting

&#x20;                  |

&#x20;                  v

&#x20;         Prediction \& Results

&#x20;                  |

&#x20;          +-------+-------+

&#x20;          |               |

&#x20;          v               v

&#x20;    React Charts      Email Alerts

&#x20;                      (SendGrid)

```



\## 🛠️ Technology Stack



| Category | Technologies |

|---|---|

| Frontend | React, Vite, JavaScript, HTML, CSS |

| Backend | Python, FastAPI, Uvicorn |

| Machine Learning | TensorFlow/Keras, LSTM, Scikit-learn |

| Data Analysis | Pandas, NumPy, yfinance |

| Technical Analysis | SMMA, RSI, MACD |

| Database | SQLite, MySQL, SQLAlchemy |

| Email Notifications | SendGrid |

| Testing | Pytest |

| Containerization | Docker, Docker Compose |

| Version Control | Git, GitHub |



\## 🧠 Machine Learning Approach



Trendline uses an LSTM-based deep learning model to learn patterns from historical closing prices.



\*\*Model workflow\*\*



1\. Retrieve historical stock market data.

2\. Prepare and preprocess closing-price values.

3\. Scale the values to the range `\[0, 1]` using `MinMaxScaler`.

4\. Create input sequences from the preceding 60 trading days.

5\. Train the LSTM network using historical sequences.

6\. Predict the next trading day's closing price.

7\. Display the forecast alongside historical data.



\*\*Model architecture\*\*



```text

Input: Previous 60 Closing Prices

&#x20;             |

&#x20;          LSTM (50)

&#x20;             |

&#x20;       Dropout (0.2)

&#x20;             |

&#x20;          LSTM (50)

&#x20;             |

&#x20;       Dropout (0.2)

&#x20;             |

&#x20;         Dense (25)

&#x20;             |

&#x20;          Dense (1)

&#x20;             |

&#x20;  Next-Day Price Forecast

```



The model uses the Adam optimizer and Mean Squared Error (MSE) loss. The exact forecast quality depends on the stock, data quality, training configuration, and market conditions.



\## 📉 Technical Indicators



| Indicator | Purpose |

|---|---|

| SMMA | Smooths price fluctuations to help identify underlying trends. |

| RSI | Measures the relative strength of recent gains and losses on a 0–100 scale. |

| MACD | Compares moving averages to examine momentum and potential trend changes. |



The application uses 14-period SMMA and RSI calculations and the standard 12/26/9 MACD configuration, as implemented in the project.



\## 🚀 Getting Started



\### Option 1: Run with Docker



Docker is the recommended option for running the containerized application.



\*\*Prerequisites\*\*

\- Docker Desktop installed and running.

\- Git installed.

\- Internet access for retrieving stock market data.



\*\*1. Clone the repository\*\*



```bash

git clone https://github.com/pratikshap2810-star/stock-trend-analyzer.git

cd stock-trend-analyzer

```



\*\*2. Configure environment variables\*\*



Review `backend/.env.example` and create the environment configuration required by your project. Configure database and email settings if needed.



Do not commit `.env` files, passwords, API keys, or other secrets to GitHub.



\*\*3. Build and start the application\*\*



```bash

docker compose up --build -d

```



\*\*4. Open the application\*\*



\- Frontend dashboard: http://localhost:5173

\- FastAPI documentation: http://localhost:8000/docs

\- Backend health check: http://localhost:8000/health



\*\*5. Stop the application\*\*



```bash

docker compose down

```



If your Compose configuration uses a different port mapping or requires additional environment variables, follow the configuration in `compose.yaml`.



\### Option 2: Run Locally on Windows



\*\*Backend setup\*\*



Open a terminal in the project directory:



```powershell

cd backend

py -3.11 -m venv venv

venv\\Scripts\\activate

python -m pip install -r requirements.txt

```



Create a `.env` file based on `.env.example`, then start the API:



```powershell

uvicorn app.main:app --reload

```



\*\*Frontend setup\*\*



Open a second terminal:



```powershell

cd frontend

npm install

npm run dev

```



Open http://localhost:5173 in your browser.



> If Python 3.11 is not installed, use a Python version compatible with the project's dependencies. The local startup scripts provided in the repository can also be used where applicable.



\## 📊 How to Use the Application



1\. Open the React dashboard.

2\. Enter a stock ticker, such as `AAPL`, `TSLA`, or `INFY.NS`.

3\. Fetch historical prices and run the analysis.

4\. Review the calculated indicators and stock price charts.

5\. Train the LSTM model and view the next-day closing-price forecast.

6\. Configure an email address and alert threshold if you want notifications.



Forecasts are estimates based on historical data, not guaranteed future prices or buy/sell recommendations.



\## 🔔 Email Alert Configuration



The project supports email notifications through SendGrid.



To configure real email delivery:



1\. Create a SendGrid account and verify a sender email address.

2\. Generate an API key.

3\. Add the required settings to your local backend `.env` file.



Example:



```env

SENDGRID\_API\_KEY=your\_sendgrid\_api\_key

ALERT\_FROM\_EMAIL=your\_verified\_sender@example.com

```



Use the exact variable names expected by your backend configuration. Keep the API key private. When the API key is absent, the application's development-mode behavior depends on the alert service implementation.



\## 🧪 Testing



The backend includes a Pytest testing module for validating indicator calculations and API functionality.



Run the tests from the backend directory:



```bash

cd backend

pytest tests/ -v

```



The documented test coverage includes:



\- SMMA calculation and output shape.

\- RSI range and edge cases.

\- MACD histogram calculations.

\- API health-check functionality.

\- Stock history endpoint behavior.

\- Alert rule operations.

\- Training, prediction, and prediction-history workflows.



The project documentation reports 14 tests. Run the test suite in your current environment to confirm the latest results.



\## 📁 Project Structure



```text

stock-trend-analyzer/

├── backend/

│   ├── app/

│   │   ├── main.py

│   │   ├── config.py

│   │   ├── schemas.py

│   │   ├── database/

│   │   │   └── db.py

│   │   ├── models/

│   │   ├── routes/

│   │   └── services/

│   │       ├── indicators.py

│   │       ├── data\_fetcher.py

│   │       ├── lstm\_model.py

│   │       └── alert\_service.py

│   ├── tests/

│   ├── seed\_test\_data.py

│   ├── requirements.txt

│   └── .env.example

├── frontend/

│   ├── src/

│   │   ├── App.jsx

│   │   ├── api.js

│   │   └── components/

│   ├── package.json

│   └── Dockerfile

├── compose.yaml

├── .dockerignore

├── .gitignore

└── README.md

```



\## 🔍 Engineering Highlights



This project demonstrates practical experience with:



\- Building a full-stack application with a React frontend and FastAPI backend.

\- Designing REST APIs for data analysis and machine learning workflows.

\- Integrating historical financial data with technical analysis.

\- Developing an LSTM-based time-series forecasting pipeline.

\- Persisting application data with SQLAlchemy and relational databases.

\- Writing automated tests for analytical functions and API endpoints.

\- Integrating third-party email notification services.

\- Containerizing application components with Docker Compose.

\- Managing source code and project documentation using Git and GitHub.



\## ⚠️ Limitations and Future Improvements



\*\*Current limitations\*\*



\- Stock market prices are noisy and difficult to predict accurately.

\- The `yfinance` data source may experience rate limits or changes.

\- The next-day forecast is an estimate, not a reliable trading signal.

\- The application does not include a full authentication and authorization system.



\*\*Potential future enhancements\*\*



\- Add model evaluation metrics such as MAE, RMSE, and directional accuracy.

\- Compare LSTM forecasts against simple baseline models.

\- Introduce model versioning and scheduled retraining.

\- Add user authentication and individual alert preferences.

\- Improve logging, monitoring, and API error handling.

\- Deploy the frontend and backend to a cloud hosting platform.



\## 👩‍💻 Author



\*\*Pratiksha Mogal\*\*



MCA Student | Aspiring Software Developer | Machine Learning Enthusiast



\- \*\*GitHub:\*\* \[@pratikshap2810-star](https://github.com/pratikshap2810-star)

\- \*\*LinkedIn:\*\* \[Connect with me](https://www.linkedin.com/in/pratiksha-mogal-4049b3406/)



\## 📌 Disclaimer



This project is developed for educational and demonstration purposes. It is not financial advice. Forecasts may be inaccurate, and users should not make investment decisions based solely on model predictions.



\---



⭐ If you find this project interesting, feel free to explore the repository and share feedback.



