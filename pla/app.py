import streamlit as st

from plant_agent import ask_agent
from logger import initialize_database, get_interactions


st.set_page_config(
    page_title="Plant Advisory Agent",
    page_icon="🌱",
    layout="wide"
)


initialize_database()


st.title("🌱 Plant Advisory Agent")

st.write(
    "A deterministic plant-care advisory system "
    "using rule-based intent detection, JSON knowledge "
    "templates, LangChain and Groq."
)


st.divider()


question = st.text_area(
    "Ask your plant-care question:",
    placeholder=(
        "Example: How often should I water my plant?"
    ),
    height=120
)


if st.button(
    "Ask Plant Advisor",
    type="primary"
):

    if not question.strip():

        st.warning(
            "Please enter a plant-care question."
        )

    else:

        with st.spinner(
            "Analyzing your question..."
        ):

            result = ask_agent(
                question
            )

        st.subheader(
            "Plant Advisor Response"
        )

        st.success(
            result["response"]
        )

        st.caption(
            f"Detected Intent: {result['intent']}"
        )

        st.caption(
            f"Response Time: "
            f"{result['response_time']:.4f} seconds"
        )


st.divider()


st.subheader(
    "Interaction History"
)


history = get_interactions()


if history:

    for row in history:

        timestamp = row[0]
        user_question = row[1]
        intent = row[2]
        response_time = row[3]
        response = row[4]

        with st.expander(
            f"{timestamp} | {intent}"
        ):

            st.write(
                f"**Question:** {user_question}"
            )

            st.write(
                f"**Response:** {response}"
            )

            st.write(
                f"**Response Time:** "
                f"{response_time:.4f} seconds"
            )

else:

    st.info(
        "No interactions recorded yet."
    )