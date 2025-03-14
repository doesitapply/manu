class MockOpenManusAgent:
    """A simplified mock implementation of OpenManusAgent for development/testing"""
    
    def __init__(self):
        self.name = "MockOpenManusAgent"
    
    def run(self, prompt):
        """Process a prompt and return a legal analysis"""
        # Basic logic to simulate OpenManus responses
        if "contract" in prompt.lower():
            return "Based on contract law principles, the key elements to consider include: offer, acceptance, consideration, legal capacity, and lawful purpose. The analysis would typically examine whether all parties have provided clear consent and if the terms are sufficiently definite."
        
        elif "lawsuit" in prompt.lower() or "litigation" in prompt.lower():
            return "From a litigation perspective, key factors include: standing, jurisdiction, applicable statutes of limitations, burden of proof, and available remedies. A proper analysis would examine the strength of evidence, legal precedent, and procedural requirements specific to the jurisdiction."
        
        elif "rights" in prompt.lower():
            return "When examining legal rights in this context, it's important to consider: statutory protections, common law principles, constitutional provisions, and any binding agreements between parties. The analysis should include examining potential limitations, exceptions, and enforcement mechanisms."
        
        else:
            return "This legal question would require analysis of the applicable laws, relevant precedents, and specific factual circumstances. A complete legal assessment would examine jurisdiction-specific requirements, potential liabilities, available defenses, and procedural considerations." 