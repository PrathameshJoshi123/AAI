import json
import re
import time

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from config import GROQ_API_KEY, GROQ_MODEL
from prompts import (
    SYSTEM_PROMPT,
    THEORY_PROMPT,
    ALGORITHM_PROMPT,
    PROGRAMMING_PROMPT,
    DEBUGGING_PROMPT
)
from logger import log_interaction


FALLBACK_RESPONSE = (
    "Sorry, I can answer only predefined plant-care questions "
    "available in my knowledge base."
)


def load_templates():
    with open(
        "templates.json",
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def normalize_text(text):
    text = text.lower().strip()

    text = re.sub(
        r"[^\w\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text


def detect_intent(question, templates):
    normalized_question = normalize_text(question)

    best_intent = None
    best_score = 0

    for intent_name, data in templates.items():

        score = 0

        for keyword in data["keywords"]:

            normalized_keyword = normalize_text(keyword)

            if normalized_keyword in normalized_question:
                score += len(normalized_keyword.split())

        if score > best_score:
            best_score = score
            best_intent = intent_name

    return best_intent


def detect_question_type(question):
    question = normalize_text(question)

    if any(
        word in question
        for word in [
            "what is",
            "what are",
            "define",
            "definition",
            "meaning"
        ]
    ):
        return "definition"

    if any(
        word in question
        for word in [
            "how",
            "steps",
            "procedure",
            "process",
            "method"
        ]
    ):
        return "algorithm"

    if any(
        word in question
        for word in [
            "example",
            "examples"
        ]
    ):
        return "example"

    if any(
        word in question
        for word in [
            "compare",
            "difference",
            "versus",
            "vs"
        ]
    ):
        return "comparison"

    if any(
        word in question
        for word in [
            "code",
            "python",
            "program"
        ]
    ):
        return "programming"

    if any(
        word in question
        for word in [
            "error",
            "bug",
            "not working",
            "problem"
        ]
    ):
        return "debugging"

    return "general"


def select_prompt(question_type):

    prompt_map = {
        "definition": THEORY_PROMPT,
        "algorithm": ALGORITHM_PROMPT,
        "programming": PROGRAMMING_PROMPT,
        "debugging": DEBUGGING_PROMPT,
        "general": SYSTEM_PROMPT
    }

    return prompt_map.get(
        question_type,
        SYSTEM_PROMPT
    )


def validate_response(response, template):
    if not response:
        return False

    response = response.strip()

    if len(response) < 10:
        return False

    return True


def call_groq(question, template, question_type):

    prompt = select_prompt(question_type)

    full_system_prompt = f"""
{prompt}

AUTHORITATIVE KNOWLEDGE-BASE TEMPLATE:

{template}

IMPORTANT:
Return only information supported by the template.
Do not add outside knowledge.
"""

    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=0,
        top_p=1,
        max_tokens=300
    )

    messages = [
        SystemMessage(
            content=full_system_prompt
        ),
        HumanMessage(
            content=question
        )
    ]

    result = llm.invoke(messages)

    return result.content.strip()

def check_ambiguity(question):

    normalized = normalize_text(question)

    if normalized in [
        "tell me about plants",
        "explain plants",
        "help me with my plant",
        "my plant has a problem"
    ]:
        return (
            "Could you please clarify your question? "
            "For example, are you asking about watering, "
            "fertilizer, sunlight, soil, pests, diseases, "
            "propagation, or repotting?"
        )

    return None

def ask_agent(question):

    start_time = time.perf_counter()

    templates = load_templates()

    clarification = check_ambiguity(question)

    if clarification:

        elapsed = time.perf_counter() - start_time

        log_interaction(
            question,
            "clarification",
            elapsed,
            clarification
        )

        return {
            "intent": "clarification",
            "response": clarification,
            "response_time": elapsed
        }

    intent = detect_intent(
        question,
        templates
    )

    if intent is None:

        response = FALLBACK_RESPONSE

        elapsed = time.perf_counter() - start_time

        log_interaction(
            question,
            "unknown",
            elapsed,
            response
        )

        return {
            "intent": "unknown",
            "response": response,
            "response_time": elapsed
        }

    template = templates[intent]["response"]

    question_type = detect_question_type(question)

    try:

        response = call_groq(
            question,
            template,
            question_type
        )

        if not validate_response(
            response,
            template
        ):
            response = template

    except Exception as error:

        print(
            f"Groq error: {error}"
        )

        response = template

    elapsed = time.perf_counter() - start_time

    log_interaction(
        question,
        intent,
        elapsed,
        response
    )

    print("Question Type:", question_type)
    print("Selected Prompt:")
    print(select_prompt(question_type))

    return {
        "intent": intent,
        "response": response,
        "response_time": elapsed
    }