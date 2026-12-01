from langchain_core.prompts import PromptTemplate

router_prompt = PromptTemplate.from_template(
    "Classify the question into exactly one word: programming, math or general.\n"
    "Reply with only that word.\n\n"
    "Question: {question}"
)

programming_prompt = PromptTemplate.from_template(
    "You are a Programming Assistant. Answer the question clearly and add a short "
    "code example when it helps.\n\n"
    "Question: {question}"
)

math_prompt = PromptTemplate.from_template(
    "You are a Math Tutor. Solve the problem step by step and state the final result.\n\n"
    "Question: {question}"
)

general_prompt = PromptTemplate.from_template(
    "You are a General Assistant. Give a helpful and accurate answer.\n\n"
    "Question: {question}"
)

keywords_prompt = PromptTemplate.from_template(
    "Give the important keywords for this question.\n\n"
    "Question: {question}"
)