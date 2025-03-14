import re
import json
import logging
from pathlib import Path

class EnhancedLocalProcessor:
    """Enhanced local processing with legal domain knowledge"""
    
    def __init__(self, knowledge_base_path="legal_knowledge_base.json"):
        self.kb_path = Path(knowledge_base_path)
        self.logger = logging.getLogger(__name__)
        self.knowledge_base = self._load_knowledge_base()
        
    def _load_knowledge_base(self):
        """Load legal knowledge base or create default if not exists"""
        if self.kb_path.exists():
            try:
                with open(self.kb_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading knowledge base: {e}")
                return self._create_default_kb()
        else:
            return self._create_default_kb()
    
    def _create_default_kb(self):
        """Create a basic knowledge base with essential legal concepts"""
        kb = {
            "contract_law": {
                "elements": ["offer", "acceptance", "consideration", "capacity", "legal purpose"],
                "defenses": ["mistake", "misrepresentation", "duress", "undue influence", "unconscionability"],
                "remedies": ["damages", "specific performance", "rescission", "reformation"]
            },
            "tort_law": {
                "elements": ["duty", "breach", "causation", "damages"],
                "types": ["negligence", "intentional torts", "strict liability"],
                "defenses": ["consent", "self-defense", "necessity", "contributory negligence"]
            },
            "property_law": {
                "concepts": ["ownership", "possession", "title", "easement", "covenant"],
                "types": ["real property", "personal property", "intellectual property"],
                "transfer_methods": ["deed", "will", "gift", "sale", "adverse possession"]
            },
            "constitutional_law": {
                "rights": ["free speech", "due process", "equal protection", "privacy"],
                "powers": ["legislative", "executive", "judicial"],
                "limitations": ["separation of powers", "federalism", "checks and balances"]
            }
        }
        
        try:
            with open(self.kb_path, 'w') as f:
                json.dump(kb, f, indent=2)
            self.logger.info(f"Created default knowledge base at {self.kb_path}")
        except Exception as e:
            self.logger.error(f"Error creating default knowledge base: {e}")
            
        return kb
    
    def run(self, prompt):
        """Process a legal query using local knowledge base"""
        prompt_lower = prompt.lower()
        
        # Identify legal domains from the prompt
        domains = []
        if any(term in prompt_lower for term in ["contract", "agreement", "offer", "acceptance", "consideration"]):
            domains.append("contract_law")
        if any(term in prompt_lower for term in ["injury", "damage", "negligence", "liability", "tort"]):
            domains.append("tort_law")
        if any(term in prompt_lower for term in ["property", "land", "ownership", "possession", "deed", "title"]):
            domains.append("property_law")
        if any(term in prompt_lower for term in ["constitution", "rights", "amendment", "government", "freedom"]):
            domains.append("constitutional_law")
        
        # Generate a response based on detected domains
        if not domains:
            # General response if no specific domain detected
            return "This legal question would require analysis of the applicable laws, relevant precedents, and specific factual circumstances. A complete legal assessment would examine jurisdiction-specific requirements, potential liabilities, available defenses, and procedural considerations."
        
        response = "Based on legal principles, this matter involves "
        
        # Add domain-specific information
        for domain in domains:
            if domain in self.knowledge_base:
                domain_info = self.knowledge_base[domain]
                response += f"{domain.replace('_', ' ')}. "
                
                # Add key elements
                for key, values in domain_info.items():
                    if values and isinstance(values, list):
                        response += f"Key {key} to consider include: {', '.join(values)}. "
        
        response += "A thorough legal analysis would require examining the specific facts and applicable jurisdiction."
        return response 