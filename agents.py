from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search , scrape_url , extract_pdf_text
import os
from dotenv import load_dotenv
load_dotenv()

#model setup
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

#1st agent
def build_search_agent():
    return create_agent(
        model = llm,
        tools = [web_search]
    )

#2nd agent
def build_reader_agent():
    return create_agent(
        model = llm,
        tools = [scrape_url]
    )

#writer chain
writer_prompt=ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful responses."),
    ("human", """Answer the user's question by analyzing both the PDF content and web research below.

User Question: {question}

PDF Content:
{pdf_content}

Web Research:
{web_research}

Structure your response as:
- Direct Answer to the Question
- Key Insights from the PDF
- Supporting Evidence from Web Research
- Comparison / Validation (does the web confirm or contradict the PDF?)
- Conclusion

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

#critic chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()

