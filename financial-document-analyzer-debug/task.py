## Importing libraries and files
from crewai import Task

from agents import financial_extractor, financial_analyst, risk_assessor
from tools import FinancialDocumentTool

## Creating a task to extract financial data from document
extract_financial_data = Task(
    description="Extract all financial metrics and data from the uploaded document. "
    "Read the document carefully and extract: "
    "1. Revenue figures and trends "
    "2. Profit margins and net income "
    "3. Balance sheet items (assets, liabilities, equity) "
    "4. Cash flow information "
    "5. Any key financial ratios mentioned "
    "6. Time periods covered "
    "Use ONLY the information present in the document. Do not make up any data.",

    expected_output="""A structured extraction of financial data including:
- Revenue amounts and periods
- Profit/Loss figures
- Key balance sheet items
- Cash flow data
- Any stated financial ratios
All data must be exactly as found in the document.""",

    agent=financial_extractor,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

## Creating a task to analyze financial performance
analyze_financial_performance = Task(
    description="Analyze the financial data extracted from the document. "
    "Provide a comprehensive analysis covering: "
    "1. Revenue analysis and trends "
    "2. Profitability assessment "
    "3. Liquidity position "
    "4. Debt levels and leverage "
    "5. Overall financial health "
    "Use ONLY the extracted document data. Do not speculate or provide investment advice.",

    expected_output="""Structured financial analysis in JSON format with fields:
{
  "summary": "Executive summary of financial performance",
  "revenue_analysis": "Analysis of revenue trends and composition",
  "profitability": "Assessment of profit margins and earnings",
  "liquidity": "Evaluation of liquidity position",
  "debt_analysis": "Review of debt levels and leverage",
  "risk_factors": ["list of identified risk factors based on actual data"]
}
Do not include fabricated URLs or speculative advice.""",

    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

## Creating a risk assessment task
assess_risks = Task(
    description="Identify financial risks based ONLY on the extracted document data. "
    "Analyze: "
    "1. Debt levels and debt service capacity "
    "2. Liquidity risks "
    "3. Profitability trends "
    "4. Any mentioned risk factors "
    "5. Market or industry risks explicitly stated in the document "
    "Do not create speculative risks or dramatic scenarios.",

    expected_output="""Risk assessment in JSON format:
{
  "risk_factors": ["list of factual risk factors from the document"],
  "risk_severity": "overall risk assessment (low/medium/high) based on data",
  "mitigation_suggestions": "only suggestions explicitly supported by the document"
}
Base all findings on actual document data.""",

    agent=risk_assessor,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

# Legacy task for backward compatibility (will use new multi-agent system)
analyze_financial_document = Task(
    description="Perform a comprehensive financial document analysis. "
    "Extract data, analyze financial performance, and identify risks. "
    "Use ONLY information from the uploaded document. "
    "Provide structured JSON output with factual analysis.",

    expected_output="""Comprehensive financial analysis in JSON format:
{
  "summary": "Executive summary",
  "revenue_analysis": "Revenue trends and analysis",
  "profitability": "Profit margins and earnings analysis",
  "liquidity": "Liquidity position assessment",
  "debt_analysis": "Debt and leverage review",
  "risk_factors": ["list of identified risks"]
}
No fabricated URLs, no speculative investment advice.""",

    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)
