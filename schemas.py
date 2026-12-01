from pydantic import BaseModel, Field


class Answer(BaseModel):
    answer: str = Field(description="Detailed answer to the user's question")
    summary: str = Field(description="One sentence summary of the answer")
    confidence: float = Field(ge=0, le=1, description="Confidence in the answer, between 0 and 1")


class Keywords(BaseModel):
    keywords: list[str] = Field(description="3 to 5 important keywords from the question")