# TMDB Movie Analytics

## Project Overview

TMDB Movie Analytics is a data analytics project that explores movie information using Python, Pandas, SQL, PostgreSQL, and Streamlit.

The project analyzes movie details, genres, actors, directors, keywords, ratings, budgets, and revenues. It also provides an interactive Streamlit dashboard to explore movie data through filters, visualizations, and SQL query results.

## Project Objectives

- Clean and prepare the TMDB movie dataset.
- Perform data analysis using SQL and Pandas.
- Explore trends and patterns in movie data.
- Create meaningful visualizations.
- Develop an interactive dashboard using Streamlit.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- PostgreSQL
- SQL
- Streamlit
- Jupyter Notebook

## Dataset Description

The project uses six CSV files:


Movies.csv -Movie details, budget, revenue, ratings and release dates 
Genres.csv -Genre information(kind of movie inforamation)
Movie_Genres.csv -Movie and genre mapping
Cast.csv -Actor and character information
Crew.csv - Director and crew members information
Movie_Keywords.csv - Keywords associated with movies


## Project Workflow

1. Data Cleaning – Cleaned the six CSV files, handled missing values, removed duplicates and prepared the datasets.
2. SQL Analysis – Performed 10 analytical SQL queries using PostgreSQL.
3. Pandas Analysis – Answered 10 analytical questions using Pandas.
4. Data Visualization – Created visualizations to identify patterns and trends.
5. Streamlit Dashboard – Developed an interactive application with Filters, Dashboard and Query Explorer pages.

## Key Insights

- The dataset contains 2,503 unique movies across 19 genres.
- The year 2016 recorded the highest number of movie releases, with 121 movies.
- Avatar is the highest-grossing movie in the dataset, with revenue of approximately $2.92 billion.
- Samuel L. Jackson appeared in the highest number of movies among the analyzed actors, with 39 movie appearances.
- "Based on novel or book" is the most frequently used keyword, associated with 449 movies.

## Streamlit Application Features

### 1. Filters
- Genre selection
- Release year range
- Minimum rating
- Original language selection
- Live matching movie count

### 2. Dashboard
- Total movies
- Genres represented
- Total actors
- Average movie rating
- Top 10 movies by revenue
- Genre distribution
- Budget vs. revenue analysis
- Dynamic key insights

### 3. Query Explorer
- Dropdown selection of 10 SQL analysis questions
- Query result tables
- Interactive charts
- Analytical insights

## How to Run the Project

### Step 1: Install Required Libraries

```bash
pip install pandas numpy matplotlib seaborn streamlit streamlit-option-menu "psycopg[binary]"
```

### Step 2: Configure PostgreSQL

- Install and start PostgreSQL.
- Create the database `tmdb_movie_analytics`.
- Import the six cleaned datasets into their respective tables.
- Configure the database credentials in `.streamlit/secrets.toml`.



### Step 3: Run the Streamlit Application

Open the terminal in the project folder and execute:

```bash
python -m streamlit run app.py
```

The application will open in your default browser.

## Conclusion

This project demonstrates the practical application of data cleaning, SQL querying, Pandas analysis, data visualization, and interactive dashboard development. It transforms raw movie data into meaningful insights that help explore movie industry trends and performance.