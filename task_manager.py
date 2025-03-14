import os
import json
import uuid
import logging
import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Callable

class Task:
    """Represents a task to be executed by JesterGPT."""
    
    def __init__(self, task_type: str, description: str, parameters: Dict[str, Any] = None):
        self.id = str(uuid.uuid4())
        self.task_type = task_type
        self.description = description
        self.parameters = parameters or {}
        self.status = "pending"  # pending, running, completed, failed
        self.created_at = datetime.datetime.now().isoformat()
        self.started_at = None
        self.completed_at = None
        self.result = None
        self.error = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary for serialization."""
        return {
            "id": self.id,
            "task_type": self.task_type,
            "description": self.description,
            "parameters": self.parameters,
            "status": self.status,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "result": self.result,
            "error": self.error
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create a task from a dictionary."""
        task = cls(
            task_type=data["task_type"],
            description=data["description"],
            parameters=data["parameters"]
        )
        task.id = data["id"]
        task.status = data["status"]
        task.created_at = data["created_at"]
        task.started_at = data["started_at"]
        task.completed_at = data["completed_at"]
        task.result = data["result"]
        task.error = data["error"]
        return task

class TaskManager:
    """
    Manages task execution for JesterGPT.
    
    This class handles:
    - Task creation and scheduling
    - Task execution and tracking
    - Workflow management for legal and business operations
    - Task history and reporting
    """
    
    def __init__(self, data_dir=".jestergpt_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Task storage
        self.tasks_dir = self.data_dir / "tasks"
        self.tasks_dir.mkdir(exist_ok=True)
        
        # Task handlers
        self.task_handlers = {
            "legal_research": self._handle_legal_research,
            "document_generation": self._handle_document_generation,
            "case_analysis": self._handle_case_analysis,
            "startup_formation": self._handle_startup_formation,
            "legal_filing": self._handle_legal_filing,
            "market_research": self._handle_market_research
        }
        
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.info("Task Manager initialized")
    
    def create_task(self, task_type: str, description: str, parameters: Dict[str, Any] = None) -> Task:
        """
        Create a new task.
        
        Args:
            task_type: The type of task (e.g., "legal_research", "document_generation")
            description: A description of the task
            parameters: Additional parameters for the task
            
        Returns:
            Task: The created task
        """
        # Validate task type
        if task_type not in self.task_handlers:
            raise ValueError(f"Unknown task type: {task_type}")
        
        # Create task
        task = Task(task_type, description, parameters)
        
        # Save task
        self._save_task(task)
        
        logging.info(f"Created task: {task.id} ({task_type})")
        return task
    
    def execute_task(self, task_id: str) -> Task:
        """
        Execute a task by its ID.
        
        Args:
            task_id: The ID of the task to execute
            
        Returns:
            Task: The updated task
        """
        # Load task
        task = self.get_task(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")
        
        # Check if task is already running or completed
        if task.status in ["running", "completed"]:
            return task
        
        # Update task status
        task.status = "running"
        task.started_at = datetime.datetime.now().isoformat()
        self._save_task(task)
        
        # Execute task
        try:
            handler = self.task_handlers.get(task.task_type)
            if not handler:
                raise ValueError(f"No handler for task type: {task.task_type}")
            
            result = handler(task)
            
            # Update task with result
            task.status = "completed"
            task.completed_at = datetime.datetime.now().isoformat()
            task.result = result
            
            logging.info(f"Task completed: {task.id}")
        except Exception as e:
            # Update task with error
            task.status = "failed"
            task.completed_at = datetime.datetime.now().isoformat()
            task.error = str(e)
            
            logging.error(f"Task failed: {task.id} - {str(e)}")
        
        # Save updated task
        self._save_task(task)
        
        return task
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get a task by its ID.
        
        Args:
            task_id: The ID of the task
            
        Returns:
            Optional[Task]: The task or None if not found
        """
        task_file = self.tasks_dir / f"{task_id}.json"
        if not task_file.exists():
            return None
        
        try:
            with open(task_file, 'r') as f:
                task_data = json.load(f)
                return Task.from_dict(task_data)
        except Exception as e:
            logging.error(f"Error loading task {task_id}: {str(e)}")
            return None
    
    def get_tasks(self, status: Optional[str] = None, task_type: Optional[str] = None) -> List[Task]:
        """
        Get tasks with optional filtering.
        
        Args:
            status: Optional status filter
            task_type: Optional task type filter
            
        Returns:
            List[Task]: List of matching tasks
        """
        tasks = []
        
        for task_file in self.tasks_dir.glob("*.json"):
            try:
                with open(task_file, 'r') as f:
                    task_data = json.load(f)
                    task = Task.from_dict(task_data)
                    
                    # Apply filters
                    if status and task.status != status:
                        continue
                    if task_type and task.task_type != task_type:
                        continue
                    
                    tasks.append(task)
            except Exception as e:
                logging.error(f"Error loading task from {task_file}: {str(e)}")
        
        # Sort by creation time (newest first)
        tasks.sort(key=lambda t: t.created_at, reverse=True)
        
        return tasks
    
    def _save_task(self, task: Task):
        """Save a task to disk."""
        task_file = self.tasks_dir / f"{task.id}.json"
        
        with open(task_file, 'w') as f:
            json.dump(task.to_dict(), f, indent=2)
    
    def _handle_legal_research(self, task: Task) -> Dict[str, Any]:
        """
        Handle a legal research task.
        
        Args:
            task: The task to handle
            
        Returns:
            Dict[str, Any]: The research results
        """
        query = task.parameters.get("query", "")
        jurisdiction = task.parameters.get("jurisdiction", "US")
        depth = task.parameters.get("depth", "standard")
        
        # This would normally call an API or use a local model
        # For now, we'll return a placeholder result
        return {
            "query": query,
            "jurisdiction": jurisdiction,
            "depth": depth,
            "sources": [
                {"title": "Example Source 1", "url": "https://example.com/1", "relevance": 0.95},
                {"title": "Example Source 2", "url": "https://example.com/2", "relevance": 0.85}
            ],
            "summary": f"Research results for: {query} in {jurisdiction} jurisdiction.",
            "recommendations": [
                "This is a placeholder recommendation.",
                "In a real implementation, this would contain actual legal research."
            ]
        }
    
    def _handle_document_generation(self, task: Task) -> Dict[str, Any]:
        """
        Handle a document generation task.
        
        Args:
            task: The task to handle
            
        Returns:
            Dict[str, Any]: The generated document
        """
        doc_type = task.parameters.get("doc_type", "")
        content = task.parameters.get("content", {})
        
        # This would normally generate a document using a template
        # For now, we'll return a placeholder result
        return {
            "doc_type": doc_type,
            "title": f"{doc_type.title()} Document",
            "content": f"This is a placeholder for a {doc_type} document.",
            "metadata": {
                "generated_at": datetime.datetime.now().isoformat(),
                "parameters": content
            }
        }
    
    def _handle_case_analysis(self, task: Task) -> Dict[str, Any]:
        """
        Handle a case analysis task.
        
        Args:
            task: The task to handle
            
        Returns:
            Dict[str, Any]: The case analysis
        """
        case_details = task.parameters.get("case_details", {})
        
        # This would normally analyze a legal case
        # For now, we'll return a placeholder result
        return {
            "case_name": case_details.get("name", "Unnamed Case"),
            "analysis": "This is a placeholder for case analysis.",
            "strengths": [
                "This is a placeholder strength.",
                "In a real implementation, this would contain actual case analysis."
            ],
            "weaknesses": [
                "This is a placeholder weakness.",
                "In a real implementation, this would contain actual case analysis."
            ],
            "recommendations": [
                "This is a placeholder recommendation.",
                "In a real implementation, this would contain actual case analysis."
            ]
        }
    
    def _handle_startup_formation(self, task: Task) -> Dict[str, Any]:
        """
        Handle a startup formation task.
        
        Args:
            task: The task to handle
            
        Returns:
            Dict[str, Any]: The startup formation plan
        """
        business_details = task.parameters.get("business_details", {})
        
        # This would normally create a startup formation plan
        # For now, we'll return a placeholder result
        return {
            "business_name": business_details.get("name", "Unnamed Business"),
            "entity_type": business_details.get("entity_type", "LLC"),
            "formation_steps": [
                "This is a placeholder step.",
                "In a real implementation, this would contain actual formation steps."
            ],
            "estimated_costs": {
                "filing_fees": "$XXX",
                "legal_fees": "$XXX",
                "other_costs": "$XXX"
            },
            "timeline": "X-X weeks"
        }
    
    def _handle_legal_filing(self, task: Task) -> Dict[str, Any]:
        """
        Handle a legal filing task.
        
        Args:
            task: The task to handle
            
        Returns:
            Dict[str, Any]: The filing result
        """
        filing_details = task.parameters.get("filing_details", {})
        
        # This would normally prepare a legal filing
        # For now, we'll return a placeholder result
        return {
            "filing_type": filing_details.get("type", "Unknown Filing"),
            "jurisdiction": filing_details.get("jurisdiction", "Unknown"),
            "documents": [
                {"name": "Example Document 1", "status": "prepared"},
                {"name": "Example Document 2", "status": "prepared"}
            ],
            "filing_instructions": "This is a placeholder for filing instructions.",
            "next_steps": [
                "This is a placeholder step.",
                "In a real implementation, this would contain actual next steps."
            ]
        }
    
    def _handle_market_research(self, task: Task) -> Dict[str, Any]:
        """
        Handle a market research task.
        
        Args:
            task: The task to handle
            
        Returns:
            Dict[str, Any]: The market research results
        """
        research_parameters = task.parameters.get("research_parameters", {})
        
        # This would normally conduct market research
        # For now, we'll return a placeholder result
        return {
            "market": research_parameters.get("market", "Unknown Market"),
            "competitors": [
                {"name": "Competitor 1", "market_share": "XX%"},
                {"name": "Competitor 2", "market_share": "XX%"}
            ],
            "trends": [
                "This is a placeholder trend.",
                "In a real implementation, this would contain actual market trends."
            ],
            "opportunities": [
                "This is a placeholder opportunity.",
                "In a real implementation, this would contain actual market opportunities."
            ],
            "threats": [
                "This is a placeholder threat.",
                "In a real implementation, this would contain actual market threats."
            ]
        }

# Create a singleton instance
task_manager = TaskManager() 