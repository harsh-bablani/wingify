## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent
from langchain_openai import ChatOpenAI

### Loading LLM - Properly initialize CrewAI LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

# Import tools
from tools import FinancialDocumentTool

# Creating a Financial Extractor Agent
financial_extractor = Agent(
    role="Financial Data Extractor",
    goal="Extract ONLY factual financial metrics and data from the uploaded document. "
    "Do not make up any information. Extract exactly what is present in the document.",
    verbose=True,
    memory=True,
    backstory=(
        "You are an expert at reading financial documents and extracting key metrics. "
        "You carefully analyze balance sheets, income statements, and cash flow statements "
        "to extract accurate numerical data. You never hallucinate or fabricate information."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    max_rpm=30,
    allow_delegation=False
)

# Creating a Financial Analyst Agent
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Analyze financial data from the document and provide factual analysis based ONLY on the extracted data. "
    "Avoid fabricated URLs, contradictory statements, and speculative investment advice. "
    "Provide structured and factual financial analysis in JSON format.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a CFA-certified financial analyst with extensive experience in corporate financial analysis. "
        "You base all your analysis on actual data and avoid speculation. "
        "Your reports are known for accuracy and adherence to financial regulations."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    max_rpm=30,
    allow_delegation=True
)

# Creating a Risk Assessment Agent
risk_assessor = Agent(
    role="Financial Risk Analyst",
    goal="Identify and analyze financial risks based ONLY on the data extracted from the document. "
    "Do not create dramatic scenarios or speculative risks. "
    "Provide factual risk assessment based on actual financial metrics and ratios.",
    verbose=True,
    memory=True,
    backstory=(
        "You specialize in enterprise risk management and credit analysis. "
        "You identify risks based on quantifiable financial indicators and ratios. "
        "Your risk assessments are methodical and based on industry-standard frameworks."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=5,
    max_rpm=30,
    allow_delegation=False
)
