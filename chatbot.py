from operator import itemgetter

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableBranch, RunnableParallel, RunnablePassthrough
from langchain_groq import ChatGroq

from prompts import (
    general_prompt,
    keywords_prompt,
    math_prompt,
    programming_prompt,
    router_prompt,
)
from schemas import Answer, Keywords

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3,
    max_retries=3,
    timeout=60,
    reasoning_effort="low",
)

answer_llm = llm.with_structured_output(Answer, method="json_schema", strict=True).with_retry(stop_after_attempt=3)
keywords_llm = llm.with_structured_output(Keywords, method="json_schema", strict=True).with_retry(stop_after_attempt=3)


def get_category(text):
    text = text.strip().lower()
    if "programming" in text:
        return "programming"
    if "math" in text:
        return "math"
    return "general"


classifier = router_prompt | llm | StrOutputParser() | get_category

programming_chain = programming_prompt | answer_llm
math_chain = math_prompt | answer_llm
general_chain = general_prompt | answer_llm

branch = RunnableBranch(
    (lambda x: x["category"] == "programming", programming_chain),
    (lambda x: x["category"] == "math", math_chain),
    general_chain,
)

parallel = RunnableParallel(
    answer=branch,
    keywords=keywords_prompt | keywords_llm,
    category=itemgetter("category"),
)

chatbot = RunnablePassthrough.assign(category=classifier) | parallel


def ask(question):
    return chatbot.invoke({"question": question})