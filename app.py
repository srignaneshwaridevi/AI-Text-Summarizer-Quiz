import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
import json

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Page title
st.set_page_config(page_title="Text Summarizer & Quiz Generator")

st.title("📚 Text Summarizer & Quiz Generator")
st.write("Generate an AI summary and test your knowledge with an interactive quiz.")

# Text input
text = st.text_area(
    "Enter your text:",
    height=250,
    placeholder="Paste your study material here..."
)

# Session states
if "summary" not in st.session_state:
    st.session_state.summary = ""

if "questions" not in st.session_state:
    st.session_state.questions = []

if "score" not in st.session_state:
    st.session_state.score = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False


# ---------------------------------------------------
# GENERATE SUMMARY
# ---------------------------------------------------

if st.button("📝 Generate Summary"):

    if not text.strip():
        st.warning("Please enter some text.")

    elif not api_key:
        st.error("Gemini API key not found. Please check your .env file.")

    else:
        try:
            client = genai.Client(api_key=api_key)

            summary_prompt = f"""
Summarize the following text in simple and clear English.

Requirements:
- Keep the important points.
- Remove unnecessary information.
- Make it easy for a college student to understand.

Text:
{text}
"""

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=summary_prompt
            )

            st.session_state.summary = response.text
            st.session_state.questions = []
            st.session_state.score = None
            st.session_state.submitted = False

            st.success("Summary generated successfully!")

        except Exception as e:
            st.error(f"Error generating summary: {e}")


# ---------------------------------------------------
# DISPLAY SUMMARY
# ---------------------------------------------------

if st.session_state.summary:

    st.subheader("📄 AI Generated Summary")

    st.write(st.session_state.summary)


    # ---------------------------------------------------
    # GENERATE QUIZ
    # ---------------------------------------------------

    if st.button("🎯 Generate Quiz"):

        try:
            client = genai.Client(api_key=api_key)

            quiz_prompt = f"""
Create exactly 5 multiple-choice questions based ONLY on the summary below.

Each question must have:
- One question
- Four options
- One correct answer

Return ONLY valid JSON.

Use exactly this format:

{{
    "questions": [
        {{
            "question": "Question here",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "answer": "Correct option text"
        }}
    ]
}}

Important:
- Create exactly 5 questions.
- Each question must have exactly 4 options.
- The answer must exactly match one of the options.
- Do not include any text outside the JSON.

Summary:
{st.session_state.summary}
"""

            quiz_response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=quiz_prompt
            )

            quiz_text = quiz_response.text.strip()

            # Convert AI response to JSON
            quiz_data = json.loads(quiz_text)

            st.session_state.questions = quiz_data["questions"]
            st.session_state.score = None
            st.session_state.submitted = False

            st.success("5 MCQs generated successfully!")

        except json.JSONDecodeError:
            st.error("Quiz format error. Please click Generate Quiz again.")

        except Exception as e:
            st.error(f"Error generating quiz: {e}")


# ---------------------------------------------------
# DISPLAY INTERACTIVE QUIZ
# ---------------------------------------------------

if st.session_state.questions:

    st.subheader("🎯 Interactive Quiz")

    st.write("Select one answer for each question.")

    for i, question in enumerate(st.session_state.questions):

        st.write(f"### Question {i + 1}")
        st.write(question["question"])

        st.radio(
            "Choose your answer:",
            question["options"],
            index=None,
            key=f"question_{i}"
        )


    # ---------------------------------------------------
    # SUBMIT QUIZ
    # ---------------------------------------------------

    if st.button("✅ Submit Quiz"):

        score = 0
        all_answered = True

        for i, question in enumerate(st.session_state.questions):

            selected_answer = st.session_state.get(
                f"question_{i}"
            )

            if selected_answer is None:
                all_answered = False
                break

            if selected_answer == question["answer"]:
                score += 1

        if not all_answered:

            st.warning("Please answer all 5 questions before submitting.")

        else:

            st.session_state.score = score
            st.session_state.submitted = True


# ---------------------------------------------------
# DISPLAY RESULT
# ---------------------------------------------------

if st.session_state.submitted:

    st.subheader("🏆 Quiz Result")

    score = st.session_state.score
    total = len(st.session_state.questions)

    st.success(f"Your Score: {score}/{total}")

    percentage = (score / total) * 100

    st.write(f"**Percentage: {percentage:.0f}%**")


    # Feedback
    if percentage == 100:
        st.balloons()
        st.success("Excellent! 🎉")

    elif percentage >= 60:
        st.info("Good job! 👍 Keep learning.")

    else:
        st.warning("Keep practicing and try again. 📖")


    # ---------------------------------------------------
    # SHOW CORRECT ANSWERS
    # ---------------------------------------------------

    st.subheader("📋 Answer Review")

    for i, question in enumerate(st.session_state.questions):

        selected_answer = st.session_state.get(
            f"question_{i}"
        )

        if selected_answer == question["answer"]:

            st.write(
                f"Q{i + 1}: ✅ Correct"
            )

        else:

            st.write(
                f"Q{i + 1}: ❌ Correct Answer: "
                f"{question['answer']}"
            )