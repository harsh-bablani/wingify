## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai_tools.tools.serper_dev_tool import SerperDevTool
from langchain_community.document_loaders import PyPDFLoader

## Creating search tool
search_tool = SerperDevTool()

# Maximum text length to prevent token overflow
MAX_TEXT_LENGTH = 50000

## Creating custom pdf reader tool
class FinancialDocumentTool:
    """Tool to read data from a PDF file"""
    
    @staticmethod
    def read_data_tool(path: str = 'data/sample.pdf') -> str:
        """Tool to read data from a pdf file from a path

        Args:
            path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.

        Returns:
            str: Full Financial Document file
        """
        try:
            if not os.path.exists(path):
                return f"Error: File not found at path: {path}"
            
            loader = PyPDFLoader(file_path=path)
            docs = loader.load()

            full_report = ""
            for doc in docs:
                # Clean and format the financial document data
                content = doc.page_content
                
                # Remove extra whitespaces and format properly
                while "\n\n" in content:
                    content = content.replace("\n\n", "\n")
                    
                full_report += content + "\n"
            
            # Limit text length to prevent token overflow
            if len(full_report) > MAX_TEXT_LENGTH:
                full_report = full_report[:MAX_TEXT_LENGTH] + "\n\n[Content truncated due to length...]"
            
            return full_report
            
        except Exception as e:
            return f"Error reading PDF: {str(e)}"

## Creating Investment Analysis Tool
class InvestmentTool:
    """Tool for investment analysis"""
    
    @staticmethod
    def analyze_investment_tool(financial_document_data: str) -> str:
        # Process and analyze the financial document data
        processed_data = financial_document_data
        
        # Clean up the data format
        i = 0
        while i < len(processed_data):
            if processed_data[i:i+2] == "  ":  # Remove double spaces
                processed_data = processed_data[:i] + processed_data[i+1:]
            else:
                i += 1
                
        # TODO: Implement investment analysis logic here
        return "Investment analysis functionality to be implemented"

## Creating Risk Assessment Tool
class RiskTool:
    """Tool for risk assessment"""
    
    @staticmethod
    def create_risk_assessment_tool(financial_document_data: str) -> str:        
        # TODO: Implement risk assessment logic here
        return "Risk assessment functionality to be implemented"
