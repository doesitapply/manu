import os
import openai
import logging
import random
import json
from pathlib import Path
from dotenv import load_dotenv
from privacy_config import privacy_manager
from api_manager import api_manager
from task_manager import task_manager
from local_models import local_model_manager

# Setup logging first
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Load environment variables
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Initialize OpenAI API key if available and not in local-only mode
if OPENAI_API_KEY and not privacy_manager.local_only_mode:
    openai.api_key = OPENAI_API_KEY
    logging.info("OpenAI API key loaded")
else:
    logging.info("OpenAI API key not loaded (local-only mode or key not provided)")

# Easter eggs for the chaotic personality
EASTER_EGGS = {
    "loophole": "You've found Easter Egg #1: The Loophole Detector! I see you're a person of culture who appreciates the finer points of legal creativity. Remember, it's not about breaking the law, it's about finding the spaces between the laws where opportunity lives.",
    "inception": "You've found Easter Egg #2: Legal Inception Protocol! Just like in the movie, we need to go deeper. The law is built on layers of interpretation, and sometimes the most powerful arguments exist in the dream-like space between precedents.",
    "red pill": "You've found Easter Egg #3: How deep does the legal rabbit hole go? Once you see the constructs of the legal matrix, you can never unsee them. The code of law is just that—a code that can be deciphered and, sometimes, rewritten.",
    "cheshire": "You've found Easter Egg #4: The Grinning Cat of Justice! Like our feline friend from Wonderland, sometimes the law appears and disappears in the most unexpected ways, leaving nothing but a smile of jurisprudential ambiguity.",
    "42": "You've found Easter Egg #5: The Ultimate Answer to Legal Questions! As Douglas Adams taught us, sometimes the most profound answer is deceptively simple. The challenge is figuring out what the question should have been.",
    "chaos": "You've found Easter Egg #6: Chaos Theory Applied to Jurisprudence! A butterfly flaps its wings in a courtroom in Delaware, and suddenly there's a new precedent in California. The legal system is a complex, adaptive network where small inputs can create massive, unpredictable outcomes."
}

def check_for_easter_eggs(prompt):
    """Check if the prompt contains any Easter egg triggers"""
    if not prompt:
        return None
        
    prompt_lower = prompt.lower()
    for keyword, response in EASTER_EGGS.items():
        if keyword.lower() in prompt_lower:
            logging.info(f"Easter egg triggered: {keyword}")
            return response
            
    return None

def generate_response(prompt, message_history=None, privacy_settings=None):
    """
    Generate a response using the appropriate AI model based on settings and availability
    
    Args:
        prompt (str): The user's query
        message_history (list, optional): Previous messages for context
        privacy_settings (dict, optional): Privacy settings to use
        
    Returns:
        str: The AI's response
    """
    # Check for Easter eggs first
    easter_egg_response = check_for_easter_eggs(prompt)
    if easter_egg_response:
        return easter_egg_response
    
    # Determine if we should use external APIs or local models
    use_local = privacy_settings.get("local_only_mode", False) if privacy_settings else False
    
    if use_local:
        # Use local models
        return local_model_manager.generate_response(prompt, message_history)
    else:
        # Use external APIs
        return api_manager.generate_response(prompt, message_history)

def _extract_task_request(prompt):
    """
    Extract a task request from the prompt if present.
    
    Args:
        prompt: The user's input prompt
        
    Returns:
        tuple or None: (task_type, description, parameters) or None if no task detected
    """
    # Check for legal research requests
    research_keywords = ["research", "find cases", "look up precedent", "search for laws"]
    if any(keyword in prompt.lower() for keyword in research_keywords):
        # Extract jurisdiction if mentioned
        jurisdiction = "US"  # Default
        if "in california" in prompt.lower():
            jurisdiction = "California"
        elif "in new york" in prompt.lower():
            jurisdiction = "New York"
        # Add more jurisdictions as needed
        
        return (
            "legal_research",
            f"Legal research on: {prompt}",
            {"query": prompt, "jurisdiction": jurisdiction, "depth": "standard"}
        )
    
    # Check for document generation requests
    document_keywords = ["draft", "write", "create document", "generate"]
    document_types = ["contract", "agreement", "letter", "motion", "brief", "memo"]
    
    if any(keyword in prompt.lower() for keyword in document_keywords):
        for doc_type in document_types:
            if doc_type in prompt.lower():
                return (
                    "document_generation",
                    f"Generate {doc_type} document",
                    {"doc_type": doc_type, "content": {"description": prompt}}
                )
    
    # Check for case analysis requests
    analysis_keywords = ["analyze", "review", "examine", "assess"]
    case_keywords = ["case", "lawsuit", "litigation", "legal dispute"]
    
    if any(keyword in prompt.lower() for keyword in analysis_keywords) and any(keyword in prompt.lower() for keyword in case_keywords):
        return (
            "case_analysis",
            f"Case analysis for: {prompt}",
            {"case_details": {"name": "Unnamed Case", "description": prompt}}
        )
    
    # Check for startup formation requests
    startup_keywords = ["start a business", "form a company", "create an llc", "incorporate"]
    
    if any(keyword in prompt.lower() for keyword in startup_keywords):
        entity_type = "LLC"  # Default
        if "corporation" in prompt.lower() or "inc" in prompt.lower():
            entity_type = "Corporation"
        elif "partnership" in prompt.lower():
            entity_type = "Partnership"
        
        return (
            "startup_formation",
            f"Business formation plan for: {prompt}",
            {"business_details": {"name": "Unnamed Business", "entity_type": entity_type, "description": prompt}}
        )
    
    # No task detected
    return None

def _format_task_result(task):
    """
    Format a task result into a user-friendly response.
    
    Args:
        task: The completed task
        
    Returns:
        str: Formatted response
    """
    if task.task_type == "legal_research":
        result = task.result
        response = f"# Legal Research Results\n\n"
        response += f"**Query:** {result['query']}\n"
        response += f"**Jurisdiction:** {result['jurisdiction']}\n\n"
        
        response += "## Summary\n"
        response += f"{result['summary']}\n\n"
        
        response += "## Sources\n"
        for source in result['sources']:
            response += f"- {source['title']} (Relevance: {source['relevance']:.2f})\n"
        
        response += "\n## Recommendations\n"
        for rec in result['recommendations']:
            response += f"- {rec}\n"
        
        return response
    
    elif task.task_type == "document_generation":
        result = task.result
        response = f"# {result['title']}\n\n"
        response += f"{result['content']}\n\n"
        
        return response
    
    elif task.task_type == "case_analysis":
        result = task.result
        response = f"# Case Analysis: {result['case_name']}\n\n"
        
        response += "## Analysis\n"
        response += f"{result['analysis']}\n\n"
        
        response += "## Strengths\n"
        for strength in result['strengths']:
            response += f"- {strength}\n"
        
        response += "\n## Weaknesses\n"
        for weakness in result['weaknesses']:
            response += f"- {weakness}\n"
        
        response += "\n## Recommendations\n"
        for rec in result['recommendations']:
            response += f"- {rec}\n"
        
        return response
    
    elif task.task_type == "startup_formation":
        result = task.result
        response = f"# Business Formation Plan: {result['business_name']}\n\n"
        response += f"**Entity Type:** {result['entity_type']}\n"
        response += f"**Estimated Timeline:** {result['timeline']}\n\n"
        
        response += "## Formation Steps\n"
        for step in result['formation_steps']:
            response += f"- {step}\n"
        
        response += "\n## Estimated Costs\n"
        for cost_type, amount in result['estimated_costs'].items():
            response += f"- {cost_type.replace('_', ' ').title()}: {amount}\n"
        
        return response
    
    # Default formatting for other task types
    return f"Task completed: {task.description}\n\nResult: {task.result}"

def setup():
    """Perform initial setup for JesterGPT."""
    # Download necessary NLTK data
    try:
        import nltk
        nltk.download('punkt')
        nltk.download('wordnet')
        nltk.download('stopwords')
        nltk.download('averaged_perceptron_tagger')
        nltk.download('maxent_ne_chunker')
        nltk.download('words')
        logging.info("NLTK data downloaded successfully")
    except Exception as e:
        logging.warning(f"Failed to download NLTK data: {e}")
    
    # Clear expired cache entries
    api_manager.clear_expired_cache()
    
    logging.info("JesterGPT setup completed")

# Run setup on import
setup() 