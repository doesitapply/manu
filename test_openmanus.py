#!/usr/bin/env python3
import logging
import json
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_openmanus_implementations():
    """Test all possible OpenManus implementations"""
    
    # Try all possible OpenManus implementations
    implementations = [
        "from openmanus import OpenManusAgent; agent = OpenManusAgent()",
        "from openmanus_api import OpenManusAPIAgent; agent = OpenManusAPIAgent()",
        "from mock_openmanus import MockOpenManusAgent; agent = MockOpenManusAgent()",
        "from enhanced_local_processor import EnhancedLocalProcessor; agent = EnhancedLocalProcessor()"
    ]

    # Test queries
    test_queries = [
        "What are the key elements of a valid contract?",
        "How do I determine if I have grounds for a lawsuit?",
        "What are my rights as a tenant in a residential lease?"
    ]

    # Try each implementation
    successful_implementation = None
    
    for impl in implementations:
        try:
            logger.info(f"Testing: {impl}")
            # Create a local namespace for exec
            local_vars = {}
            exec(impl, globals(), local_vars)
            
            # Get the agent from the local namespace
            agent = local_vars.get('agent')
            if not agent:
                logger.error("Agent not properly initialized")
                continue
            
            # Test each query
            for query in test_queries:
                logger.info(f"Query: {query}")
                result = agent.run(query)
                logger.info(f"Response: {result[:100]}...")
                
            logger.info(f"Successfully used implementation: {impl}")
            successful_implementation = impl
            break
        except Exception as e:
            logger.error(f"Failed to use implementation: {impl}")
            logger.error(f"Error: {e}")
    
    return successful_implementation

if __name__ == "__main__":
    successful_impl = test_openmanus_implementations()
    
    if successful_impl:
        print(f"\nSUCCESS: Found working implementation: {successful_impl}")
    else:
        print("\nFAILURE: No working OpenManus implementation found") 