import streamlit as st
import pandas as pd
import psycopg

from streamlit_option_menu import option_menu
st.set_page_config(
    page_title="TMDB Movie Analytics",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 TMDB Movie Analytics Dashboard")
st.write("Explore movie data, genres, ratings and revenue.")
# PostgreSQL Database Connection
try:
    conn = psycopg.connect(
        host=st.secrets["postgres"]["host"],
        dbname=st.secrets["postgres"]["database"],
        user=st.secrets["postgres"]["user"],
        password=st.secrets["postgres"]["password"],
        port=st.secrets["postgres"]["port"]
    )

    st.success("PostgreSQL Connected Successfully!")

except Exception as e:
    st.error(f"Database Connection Failed: {e}")
    # Load data from PostgreSQL
movies = pd.read_sql("SELECT * FROM movies", conn)
genres = pd.read_sql("SELECT * FROM genres", conn)
movie_genres = pd.read_sql("SELECT * FROM movie_genres", conn)
cast = pd.read_sql('SELECT * FROM "cast"', conn)
crew = pd.read_sql("SELECT * FROM crew", conn)
movie_keywords = pd.read_sql("SELECT * FROM movie_keywords", conn)

st.success("All movie datasets loaded successfully!")
# Prepare Release Year
movies["release_date"] = pd.to_datetime(
    movies["release_date"], errors="coerce"
)
movies["release_year"] = movies["release_date"].dt.year

min_year = int(movies["release_year"].min())
max_year = int(movies["release_year"].max())


with st.sidebar:
    selected = option_menu(
        menu_title="TMDB Analytics",
        options=["Filters", "Dashboard", "Query Explorer"],
        icons=["sliders", "bar-chart", "search"],
        menu_icon="film",
        default_index=0
    )
     # Genre Filter
    genre_list = sorted(genres["genre_name"].dropna().unique())
    
    selected_genres = st.multiselect(
            "Select Movie Genres",
            options=genre_list,
            default=[],
            key="selected_genres"
    )
        
    selected_years = st.slider(
            "Select Release Year Range",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year),
            key="selected_years"
    )
        # Minimum Rating Filter
    min_rating = st.slider(
        "Minimum Movie Rating",
        min_value=0.0,
        max_value=10.0,
        value=0.0,
        step=0.5,
        key="min_rating"
    )
        # Language Filter
    language_list = sorted(movies["original_language"].dropna().unique())
    
    selected_language = st.selectbox(
        "Select Original Language",
        options=["All Languages"] + language_list,
        key="selected_language"
    )


# Initialize Filter Session State
if "selected_genres" not in st.session_state:
    st.session_state.selected_genres = []

if "selected_years" not in st.session_state:
    st.session_state.selected_years = (min_year, max_year)

if "min_rating" not in st.session_state:
    st.session_state.min_rating = 0.0

if "selected_language" not in st.session_state:
    st.session_state.selected_language = "All Languages"

# Apply Selected Filters
filtered_movies = movies.copy()

    # Genre Filter
if selected_genres:
    selected_genre_ids = genres[
        genres["genre_name"].isin(selected_genres)
    ]["genre_id"]

    selected_movie_ids = movie_genres[
        movie_genres["genre_id"].isin(selected_genre_ids)
    ]["movie_id"].unique()

    filtered_movies = filtered_movies[
        filtered_movies["movie_id"].isin(selected_movie_ids)
    ]

# Release Year and Rating Filter
filtered_movies = filtered_movies[
    (filtered_movies["release_year"] >= selected_years[0]) &
    (filtered_movies["release_year"] <= selected_years[1]) &
    (filtered_movies["vote_average"] >= min_rating)
    ]

# Language Filter
if selected_language != "All Languages":
       filtered_movies = filtered_movies[
        filtered_movies["original_language"] == selected_language
    ]


if selected == "Filters":
    st.header("Movie Filters")
    st.write("Select filters to explore movies.")

   


   # Display Matching Movie Count
    st.subheader("Matching Movies")

    st.metric(
    label="Total Matching Movies",
    value=len(filtered_movies)
    )
    # Display Filtered Movie Details
    st.subheader("Filtered Movie Details")

    display_columns = [
    "movie_id",
    "title",
    "release_year",
    "vote_average",
    "revenue"
     ]

    st.dataframe(
    filtered_movies[display_columns],
    use_container_width=True
     )
elif selected == "Dashboard":
    st.header("Movie Analytics Dashboard")
    st.write("Explore movie performance and insights.")
     # KPI Metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
     st.metric("Total Movies", len(filtered_movies))

    with col2:
      filtered_genres = movie_genres[
        movie_genres["movie_id"].isin(filtered_movies["movie_id"])
    ]["genre_id"].nunique()

    st.metric("Genres Represented", filtered_genres)

    with col3:
      filtered_cast = cast[
        cast["movie_id"].isin(filtered_movies["movie_id"])
    ]["person_id"].nunique()

    st.metric("Total Actors", filtered_cast)

    with col4:
      st.metric(
        "Average Rating",
        round(filtered_movies["vote_average"].mean(), 2)
    )
# Top 10 Movies by Revenue
    st.subheader("Top 10 Movies by Revenue")

    top_movies = filtered_movies.nlargest(10, "revenue")

    st.bar_chart(
        top_movies.set_index("title")["revenue"]
    )
    # Genre Distribution
    st.subheader("Movie Genre Distribution")

    genre_distribution = movie_genres[
        movie_genres["movie_id"].isin(filtered_movies["movie_id"])
].merge(
    genres,
    on="genre_id",
    how="inner"
)

    genre_counts = genre_distribution["genre_name"].value_counts()

    st.bar_chart(genre_counts)
     # Budget vs Revenue Analysis
    st.subheader("Movie Budget vs Revenue")

    budget_revenue = filtered_movies[
        (filtered_movies["budget"] > 0) &
        (filtered_movies["revenue"] > 0)
    ]

    st.scatter_chart(
        budget_revenue,
        x="budget",
        y="revenue"
    )
     # Dashboard Insight
    st.subheader("Key Insight")

    if not filtered_movies.empty:
        highest_revenue_movie = filtered_movies.loc[
            filtered_movies["revenue"].idxmax()
        ]

        st.info(
            f"The highest revenue movie in the selected filters is "
            f"{highest_revenue_movie['title']} "
            f"with revenue of ${highest_revenue_movie['revenue']:,.0f}."
        )
    else:
     st.info("No movies found for the selected filters.")
elif selected == "Query Explorer":
    st.header("SQL Query Explorer")
    st.write("Explore the results of 10 SQL analysis questions.")
    query_options = [
        "1. List all movies in the Action genre released after 2015, showing title and release date",
        "2. Find the top 10 highest-grossing movies along with the genre(s) each belongs to.",
        "3. Calculate the average budget and average revenue for each genre, sorted by average revenue descending.",
        "4. List the top 10 actors who have appeared in the most movies in the dataset.(cast)",
        "5. Find all directors who have directed more than 3 movies, along with their movie count.",
        "6. List the top 10 most frequently used keywords across all movies.",
        "7. Find movies where the budget was above the overall average budget but the revenue was below the overall average revenue.",
        "8. List all actors who have appeared in a movie directed by a specific director (e.g., Christopher Nolan).",
        "9. Find the genre with the highest average rating, considering only genres with at least 20 movies",
        "10. List the top 10 movies with the highest number of keywords tagged to them. "
    ]

    selected_query = st.selectbox(
        "Select SQL Analysis Question",
        query_options
        
    )
    st.info(selected_query)  
    if selected_query == query_options[0]:

        q1_result = pd.read_sql_query("""
            SELECT m.title, m.release_date
            FROM movies AS m
            JOIN movie_genres AS mg
                ON m.movie_id = mg.movie_id
            JOIN genres AS g
                ON mg.genre_id = g.genre_id
            WHERE g.genre_name = 'Action'
            AND m.release_date >= '2016-01-01'
            ORDER BY m.release_date;
        """, conn)

        st.subheader("Q1 Results")
        st.dataframe(q1_result, use_container_width=True)
        st.subheader("Action Movies Released After 2015")

        q1_result["release_date"] = pd.to_datetime(q1_result["release_date"])

        yearly_counts = (
        q1_result["release_date"]
        .dt.year
        .value_counts()
        .sort_index()
    )

        st.bar_chart(yearly_counts)

        st.write(
            f"Total Action movies released after 2015: {len(q1_result)}"
        
        )
        st.info(
        f"Insight: A total of {len(q1_result)} Action movies "
        "were released after 2015. This highlights the number "
        "of Action genre releases during this period."
        )
    elif selected_query == query_options[1]:

        q2_result = pd.read_sql_query("""
            WITH top_movies AS (
                SELECT movie_id, title, revenue
                FROM movies
                WHERE revenue > 0
                ORDER BY revenue DESC
                LIMIT 10
            )
            SELECT
                tm.title,
                g.genre_name,
                tm.revenue
            FROM top_movies AS tm
            JOIN movie_genres AS mg
                ON tm.movie_id = mg.movie_id
            JOIN genres AS g
                ON mg.genre_id = g.genre_id
            ORDER BY tm.revenue DESC;
        """, conn)

        st.subheader("Q2 Results")
        st.dataframe(q2_result, use_container_width=True)
        st.subheader("Top 10 Highest-Grossing Movies")

        top_revenue = q2_result.drop_duplicates(
        subset=["title"]
        ).sort_values(
        by="revenue",
        ascending=False
    )

        st.bar_chart(
        top_revenue.set_index("title")["revenue"]
    )

        st.write(f"Total records: {len(q2_result)}")
        highest_movie = top_revenue.iloc[0]

        st.info(
        f"Insight: {highest_movie['title']} has the highest "
        f"revenue among the top 10 movies, generating "
        f"${highest_movie['revenue']:,.0f}. "
        "The chart compares the revenue performance of "
        "the top-grossing movies across different genres."
    )

    elif selected_query == query_options[2]:

        q3_result = pd.read_sql_query("""
            SELECT g.genre_name,
            ROUND(AVG(NULLIF(m.budget, 0)), 2) AS average_budget,
            ROUND(AVG(NULLIF(m.revenue, 0)), 2) AS average_revenue
        FROM movies AS m
        JOIN movie_genres AS mg
            ON m.movie_id = mg.movie_id
        JOIN genres AS g
            ON mg.genre_id = g.genre_id
        GROUP BY g.genre_name
        ORDER BY average_revenue DESC;
    """, conn)

        st.subheader("Q3 Results")
        st.dataframe(q3_result, use_container_width=True)
        st.subheader("Average Revenue by Genre")

        st.bar_chart(
        q3_result.set_index("genre_name")["average_revenue"]
    )

        st.write(f"Total genres: {len(q3_result)}")
        st.info(
        "Insight: Adventure genre has the highest average revenue, "
        "followed by Animation and Family. This indicates that these "
        "genres generate higher average revenue compared to other genres."
    )
    elif selected_query == query_options[3]:
        q4_result = pd.read_sql_query("""
        SELECT
            person_id,
            actor_name,
            COUNT(DISTINCT movie_id) AS movie_count
        FROM "cast"
        GROUP BY person_id, actor_name
        ORDER BY movie_count DESC
        LIMIT 10;
    """, conn)

        st.subheader("Q4 Results")
        st.dataframe(q4_result, use_container_width=True)
        st.subheader("Top 10 Actors by Movie Count")

        st.bar_chart(
        q4_result.set_index("actor_name")["movie_count"]
    )

        st.write(f"Total actors displayed: {len(q4_result)}")
        top_actor = q4_result.iloc[0]

        st.info(
        f"Insight: {top_actor['actor_name']} has appeared in "
        f"{top_actor['movie_count']} movies, making them the "
        "most frequently appearing actor in the dataset."
    )
    elif selected_query == query_options[4]:
        q5_result = pd.read_sql_query("""
        SELECT
            person_id,
            person_name,
            COUNT(DISTINCT movie_id) AS movie_count
        FROM crew
        WHERE job = 'Director'
        GROUP BY person_id, person_name
        HAVING COUNT(DISTINCT movie_id) > 3
        ORDER BY movie_count DESC;
    """, conn)

        st.subheader("Q5 Results")
        st.dataframe(q5_result, use_container_width=True)
        st.subheader("Movies Directed by Each Director")

        st.bar_chart(
        q5_result.head(10).set_index("person_name")["movie_count"]
    )

        st.write(f"Total directors: {len(q5_result)}")
        top_director = q5_result.iloc[0]

        st.info(
        f"Insight: {top_director['person_name']} has directed "
        f"{top_director['movie_count']} movies, making them "
        "the most prolific director in this dataset. "
        f"A total of {len(q5_result)} directors have directed "
        "more than 3 movies."
    )
    elif selected_query == query_options[5]:
        q6_result = pd.read_sql_query("""
        SELECT
            keyword_id,
            keyword_name,
            COUNT(DISTINCT movie_id) AS movie_count
        FROM movie_keywords
        GROUP BY keyword_id, keyword_name
        ORDER BY movie_count DESC
        LIMIT 10;
    """, conn)

        st.subheader("Q6 Results")
        st.dataframe(q6_result, use_container_width=True)
        st.subheader("Top 10 Most Frequently Used Keywords")

        st.bar_chart(
        q6_result.set_index("keyword_name")["movie_count"]
    )

        st.write(f"Total keywords displayed: {len(q6_result)}")
        top_keyword = q6_result.iloc[0]

        st.info(
        f"Insight: '{top_keyword['keyword_name']}' is the most "
        f"frequently used keyword, appearing in "
        f"{top_keyword['movie_count']} movies. "
        "These keywords highlight recurring themes across the movie dataset."
    )
    elif selected_query == query_options[6]:
        q7_result = pd.read_sql_query("""
        SELECT
            movie_id,
            title,
            budget,
            revenue
        FROM movies
        WHERE budget > (
            SELECT AVG(budget)
            FROM movies
            WHERE budget > 0
        )
        AND revenue < (
            SELECT AVG(revenue)
            FROM movies
            WHERE revenue > 0
        )
        AND revenue > 0
        ORDER BY budget DESC;
    """, conn)

        st.subheader("Q7 Results")
        st.dataframe(q7_result, use_container_width=True)
        st.subheader("High Budget vs Low Revenue Movies")

        st.bar_chart(
        q7_result.head(10).set_index("title")[["budget", "revenue"]]
    )

        st.write(f"Total matching movies: {len(q7_result)}")
        if not q7_result.empty:
          highest_budget_movie = q7_result.iloc[0]

          st.info(
            f"Insight: {len(q7_result)} movies have budgets above "
            "the overall average but revenues below the overall average. "
            f"{highest_budget_movie['title']} has the highest budget "
             f"among these movies (${highest_budget_movie['budget']:,.0f})."
        )
        else:
           st.info("No movies matched the selected conditions.")

    elif selected_query == query_options[7]:
        q8_result = pd.read_sql_query("""
           SELECT DISTINCT
            c.person_id,
            c.actor_name,
            m.title AS movie_title
        FROM "cast" AS c
        JOIN movies AS m
            ON c.movie_id = m.movie_id
        JOIN crew AS cr
            ON m.movie_id = cr.movie_id
        WHERE cr.person_name = 'Christopher Nolan'
          AND cr.job = 'Director'
        ORDER BY m.title, c.actor_name;
    """, conn)

        st.subheader("Q8 Results")
        st.dataframe(q8_result, use_container_width=True)
        st.subheader("Actors in Christopher Nolan Movies")

        actor_counts = (
        q8_result.groupby("movie_title")["actor_name"]
        .nunique()
        .sort_values(ascending=False)
   )

        st.bar_chart(actor_counts)

        st.write(f"Total actor-movie records: {len(q8_result)}")
        total_actors = q8_result["person_id"].nunique()
        total_movies = q8_result["movie_title"].nunique()

        st.info(
        f"Insight: Christopher Nolan has directed {total_movies} "
        f"movies represented in this dataset, featuring "
        f"{total_actors} unique actors in total."
    )
    elif selected_query == query_options[8]:
        q9_result = pd.read_sql_query("""
        SELECT
            g.genre_name,
            ROUND(AVG(m.vote_average)::NUMERIC, 2) AS average_rating,
            COUNT(DISTINCT m.movie_id) AS movie_count
        FROM movies AS m
        JOIN movie_genres AS mg
            ON m.movie_id = mg.movie_id
        JOIN genres AS g
            ON mg.genre_id = g.genre_id
        WHERE m.vote_count > 0
        GROUP BY g.genre_name
        HAVING COUNT(DISTINCT m.movie_id) >= 20
        ORDER BY average_rating DESC
        LIMIT 1;
    """, conn)

        st.subheader("Q9 Results")
        st.dataframe(q9_result, use_container_width=True)
        st.subheader("Highest Rated Genre")

        st.bar_chart(
        q9_result.set_index("genre_name")["average_rating"]
    )
        if not q9_result.empty:
           top_genre = q9_result.iloc[0]

           st.info(
           f"Insight: {top_genre['genre_name']} is the highest-rated "
           f"genre with an average rating of {top_genre['average_rating']}/10, "
           f"based on {top_genre['movie_count']} movies."
        )
        else:
           st.info("No genre met the minimum requirement of 20 movies.")

        st.write(f"Total genres identified: {len(q9_result)}")
    elif selected_query == query_options[9]:
        q10_result = pd.read_sql_query("""
        SELECT
            m.movie_id,
            m.title,
            COUNT(DISTINCT mk.keyword_id) AS keyword_count
        FROM movies AS m
        JOIN movie_keywords AS mk
            ON m.movie_id = mk.movie_id
        GROUP BY m.movie_id, m.title
        ORDER BY keyword_count DESC
        LIMIT 10;
    """, conn)

        st.subheader("Q10 Results")
        st.dataframe(q10_result, use_container_width=True)
        st.subheader("Top 10 Movies by Keyword Count")

        st.bar_chart(
        q10_result.set_index("title")["keyword_count"]
    )

        st.write(f"Total movies displayed: {len(q10_result)}")
        top_keyword_movie = q10_result.iloc[0]

        st.info(
        f"Insight: {top_keyword_movie['title']} has the highest "
        f"number of tagged keywords, with "
        f"{top_keyword_movie['keyword_count']} unique keywords. "
        "Movies with more keywords have richer keyword metadata "
        "in this dataset."
    )