
import streamlit as st
import requests
import google.genai as genai
from datetime import date, timedelta

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="News AI Summarizer",
    page_icon="📰",
    layout="wide"
)

st.title("📰 News AI Summarizer")
st.subheader("Get any news topic explained in 10 key points")

st.write(
    "Enter a topic and let AI find and summarize "
    "the latest relevant news for you."
)

# --------------------------------
# 2. API CONNECTIONS
# --------------------------------

news_api_key = st.secrets["NEWS_API_KEY"]
gemini_api_key = st.secrets["GEMINI_API_KEY"]

client = genai(api_key=gemini_api_key)

# --------------------------------
# 3. FUNCTION TO FETCH NEWS
# --------------------------------

def fetch_news(topic):

    url = "https://newsapi.org/v2/everything"

    parameters = {
        "q": topic,
        "from": (date.today() - timedelta(days=7)).isoformat(),
        "to": date.today().isoformat(),
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": 20,
        "apiKey": news_api_key
    }

    response = requests.get(
        url,
        params=parameters,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("status") != "ok":
        raise ValueError(data.get("message", "News API error"))

    return data.get("articles", [])


# --------------------------------
# 4. FUNCTION TO GENERATE SUMMARY
# --------------------------------

def generate_summary(topic, articles):

    news_content = ""

    for i, article in enumerate(articles, start=1):

        news_content += f"""
        Article {i}
        Title: {article.get('title')}
        Source: {article.get('source', {}).get('name')}
        Date: {article.get('publishedAt')}
        Description: {article.get('description')}
        Content: {article.get('content')}
        URL: {article.get('url')}
        """

    prompt = f"""
    You are a professional news research analyst.

    Analyse the following news articles about: {topic}

    Generate exactly 10 important key points.

    Instructions:
    1. Use simple and understandable English.
    2. Include the most important developments.
    3. Focus on facts, figures and major events.
    4. Avoid repeating the same information.
    5. Do not invent facts or statistics.
    6. Mention when information is unclear or conflicting.
    7. Base your answer only on the supplied articles.
    8. If the articles do not provide enough information,
       clearly mention the limitation.

    News Articles:
    {news_content}

    Output format:

    1. Key Point:
       Explanation

    Continue until exactly 10 points are generated.
    """

    result = client.responses.create(
        model="gemini-3.5-flash",
        input=prompt
    )

    return result.output_text


# --------------------------------
# 5. USER INPUT
# --------------------------------

topic = st.text_input(
    "Enter your news topic",
    placeholder="Example: India's economy in 2026"
)

search_button = st.button(
    "Generate 10 Key Points",
    type="primary"
)


# --------------------------------
# 6. DISPLAY RESULTS
# --------------------------------

if search_button:

    if not topic.strip():

        st.warning("Please enter a news topic.")

    else:

        try:

            with st.spinner("Searching for latest news..."):

                articles = fetch_news(topic)

            if not articles:

                st.warning(
                    "No relevant news articles found. "
                    "Try another topic."
                )

            else:

                st.success(
                    f"Found {len(articles)} relevant articles."
                )

                with st.spinner(
                    "AI is analysing the news..."
                ):

                    summary = generate_summary(
                        topic,
                        articles
                    )

                st.divider()

                st.header("Your News Summary")

                st.write(f"**Topic:** {topic}")

                st.markdown(summary)

                st.divider()

                st.subheader("Original News Sources")

                for article in articles:

                    st.markdown(
                        f"- [{article.get('title')}]"
                        f"({article.get('url')})"
                    )

        except Exception as e:

            st.error(f"Something went wrong: {e}")
