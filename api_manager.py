import os
import json
import time
import logging
import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

class APIManager:
    """
    Manages API usage, costs, and optimization for JesterGPT.
    
    This class handles:
    - API key management for multiple providers
    - Cost tracking and budgeting
    - Request caching to reduce unnecessary API calls
    - Fallback mechanisms between different API providers
    - Usage statistics and reporting
    """
    
    def __init__(self, data_dir=".jestergpt_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # API usage tracking
        self.usage_file = self.data_dir / "api_usage.json"
        self.cache_file = self.data_dir / "api_cache.json"
        
        # Default settings
        self.enable_cost_tracking = True
        self.max_daily_budget = 1.0  # Default $1 per day
        self.enable_caching = True
        self.cache_ttl = 86400  # 24 hours in seconds
        self.prefer_local_execution = True
        
        # API cost estimates ($ per 1000 tokens)
        self.api_costs = {
            "openai": {
                "gpt-4": {"input": 0.03, "output": 0.06},
                "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002}
            },
            "anthropic": {
                "claude-3-opus": {"input": 0.015, "output": 0.075},
                "claude-3-sonnet": {"input": 0.003, "output": 0.015}
            },
            "deepseek": {
                "deepseek-chat": {"input": 0.0005, "output": 0.0025}
            }
        }
        
        # Initialize usage data
        self._load_usage_data()
        self._load_cache_data()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.info("API Manager initialized")
    
    def _load_usage_data(self):
        """Load API usage data from file or initialize if not exists."""
        if self.usage_file.exists():
            try:
                with open(self.usage_file, 'r') as f:
                    self.usage_data = json.load(f)
            except json.JSONDecodeError:
                self.usage_data = self._initialize_usage_data()
        else:
            self.usage_data = self._initialize_usage_data()
    
    def _initialize_usage_data(self):
        """Initialize a new usage data structure."""
        return {
            "daily_usage": {},
            "total_usage": {
                "openai": {"requests": 0, "tokens": 0, "cost": 0.0},
                "anthropic": {"requests": 0, "tokens": 0, "cost": 0.0},
                "deepseek": {"requests": 0, "tokens": 0, "cost": 0.0},
                "openmanus": {"requests": 0}
            },
            "last_reset": datetime.datetime.now().isoformat()
        }
    
    def _load_cache_data(self):
        """Load API cache data from file or initialize if not exists."""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    self.cache_data = json.load(f)
            except json.JSONDecodeError:
                self.cache_data = {}
        else:
            self.cache_data = {}
    
    def _save_usage_data(self):
        """Save API usage data to file."""
        with open(self.usage_file, 'w') as f:
            json.dump(self.usage_data, f, indent=2)
    
    def _save_cache_data(self):
        """Save API cache data to file."""
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache_data, f, indent=2)
    
    def track_api_usage(self, provider: str, model: str, input_tokens: int, output_tokens: int):
        """
        Track API usage and calculate costs.
        
        Args:
            provider: The API provider (e.g., "openai", "anthropic")
            model: The model used (e.g., "gpt-4", "claude-3-sonnet")
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
        """
        if not self.enable_cost_tracking:
            return
        
        # Get today's date as string
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Initialize today's entry if it doesn't exist
        if today not in self.usage_data["daily_usage"]:
            self.usage_data["daily_usage"][today] = {
                "openai": {"requests": 0, "tokens": 0, "cost": 0.0},
                "anthropic": {"requests": 0, "tokens": 0, "cost": 0.0},
                "deepseek": {"requests": 0, "tokens": 0, "cost": 0.0},
                "openmanus": {"requests": 0}
            }
        
        # Calculate cost if applicable
        cost = 0.0
        if provider in self.api_costs and model in self.api_costs[provider]:
            input_cost = (input_tokens / 1000) * self.api_costs[provider][model]["input"]
            output_cost = (output_tokens / 1000) * self.api_costs[provider][model]["output"]
            cost = input_cost + output_cost
        
        # Update usage data
        if provider != "openmanus":
            self.usage_data["daily_usage"][today][provider]["requests"] += 1
            self.usage_data["daily_usage"][today][provider]["tokens"] += (input_tokens + output_tokens)
            self.usage_data["daily_usage"][today][provider]["cost"] += cost
            
            self.usage_data["total_usage"][provider]["requests"] += 1
            self.usage_data["total_usage"][provider]["tokens"] += (input_tokens + output_tokens)
            self.usage_data["total_usage"][provider]["cost"] += cost
        else:
            # OpenManus doesn't have token counts or costs
            self.usage_data["daily_usage"][today][provider]["requests"] += 1
            self.usage_data["total_usage"][provider]["requests"] += 1
        
        # Save updated usage data
        self._save_usage_data()
        
        # Log the usage
        logging.info(f"API Usage: {provider}/{model} - {input_tokens} input tokens, {output_tokens} output tokens, ${cost:.4f}")
    
    def track_openmanus_usage(self):
        """Track OpenManus usage (no tokens or costs)."""
        # Get today's date as string
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Initialize today's entry if it doesn't exist
        if today not in self.usage_data["daily_usage"]:
            self.usage_data["daily_usage"][today] = {
                "openai": {"requests": 0, "tokens": 0, "cost": 0.0},
                "anthropic": {"requests": 0, "tokens": 0, "cost": 0.0},
                "deepseek": {"requests": 0, "tokens": 0, "cost": 0.0},
                "openmanus": {"requests": 0}
            }
        
        # Update usage data
        self.usage_data["daily_usage"][today]["openmanus"]["requests"] += 1
        self.usage_data["total_usage"]["openmanus"]["requests"] += 1
        
        # Save updated usage data
        self._save_usage_data()
        
        # Log the usage
        logging.info("API Usage: OpenManus request")
    
    def check_budget_limit(self, provider: str) -> bool:
        """
        Check if the daily budget limit has been reached for a provider.
        
        Args:
            provider: The API provider to check
            
        Returns:
            bool: True if budget is available, False if limit reached
        """
        if not self.enable_cost_tracking:
            return True
        
        # Get today's date as string
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # If no usage today or provider is OpenManus, budget is available
        if today not in self.usage_data["daily_usage"] or provider == "openmanus":
            return True
        
        # Check if provider has reached budget limit
        if provider in self.usage_data["daily_usage"][today]:
            daily_cost = self.usage_data["daily_usage"][today][provider].get("cost", 0.0)
            return daily_cost < self.max_daily_budget
        
        return True
    
    def get_cached_response(self, query: str, provider: str = None) -> Optional[str]:
        """
        Get a cached response for a query if available and not expired.
        
        Args:
            query: The query string
            provider: Optional provider to restrict cache lookup
            
        Returns:
            Optional[str]: The cached response or None if not found
        """
        if not self.enable_caching:
            return None
        
        # Create a cache key from the query
        cache_key = query.strip().lower()
        
        # Check if query is in cache
        if cache_key in self.cache_data:
            cache_entry = self.cache_data[cache_key]
            
            # Check if cache entry is for the requested provider
            if provider and cache_entry["provider"] != provider:
                return None
            
            # Check if cache entry is expired
            cache_time = datetime.datetime.fromisoformat(cache_entry["timestamp"])
            current_time = datetime.datetime.now()
            age_seconds = (current_time - cache_time).total_seconds()
            
            if age_seconds <= self.cache_ttl:
                logging.info(f"Cache hit for query: {query[:50]}...")
                return cache_entry["response"]
        
        return None
    
    def cache_response(self, query: str, response: str, provider: str):
        """
        Cache a response for future use.
        
        Args:
            query: The query string
            response: The response to cache
            provider: The provider that generated the response
        """
        if not self.enable_caching:
            return
        
        # Create a cache key from the query
        cache_key = query.strip().lower()
        
        # Store in cache
        self.cache_data[cache_key] = {
            "response": response,
            "provider": provider,
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        # Save updated cache data
        self._save_cache_data()
        logging.info(f"Cached response for query: {query[:50]}...")
    
    def clear_expired_cache(self):
        """Remove expired entries from the cache."""
        if not self.enable_caching:
            return
        
        current_time = datetime.datetime.now()
        keys_to_remove = []
        
        for key, entry in self.cache_data.items():
            cache_time = datetime.datetime.fromisoformat(entry["timestamp"])
            age_seconds = (current_time - cache_time).total_seconds()
            
            if age_seconds > self.cache_ttl:
                keys_to_remove.append(key)
        
        # Remove expired entries
        for key in keys_to_remove:
            del self.cache_data[key]
        
        # Save updated cache data if any entries were removed
        if keys_to_remove:
            self._save_cache_data()
            logging.info(f"Cleared {len(keys_to_remove)} expired cache entries")
    
    def get_usage_report(self) -> Dict[str, Any]:
        """
        Generate a usage report with costs and statistics.
        
        Returns:
            Dict[str, Any]: Usage report data
        """
        # Get today's date as string
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Calculate daily totals
        daily_total = {
            "requests": 0,
            "tokens": 0,
            "cost": 0.0
        }
        
        if today in self.usage_data["daily_usage"]:
            for provider, stats in self.usage_data["daily_usage"][today].items():
                if provider != "openmanus":
                    daily_total["requests"] += stats["requests"]
                    daily_total["tokens"] += stats["tokens"]
                    daily_total["cost"] += stats["cost"]
                else:
                    daily_total["requests"] += stats["requests"]
        
        # Calculate all-time totals
        total = {
            "requests": 0,
            "tokens": 0,
            "cost": 0.0
        }
        
        for provider, stats in self.usage_data["total_usage"].items():
            if provider != "openmanus":
                total["requests"] += stats["requests"]
                total["tokens"] += stats["tokens"]
                total["cost"] += stats["cost"]
            else:
                total["requests"] += stats["requests"]
        
        return {
            "daily": {
                "date": today,
                "providers": self.usage_data["daily_usage"].get(today, {}),
                "total": daily_total
            },
            "all_time": {
                "providers": self.usage_data["total_usage"],
                "total": total
            },
            "budget": {
                "daily_limit": self.max_daily_budget,
                "remaining": self.max_daily_budget - daily_total["cost"]
            }
        }
    
    def select_optimal_provider(self, query: str, context: Optional[List[Dict[str, str]]] = None) -> Tuple[str, str]:
        """
        Select the optimal API provider and model for a given query.
        
        Args:
            query: The user's query
            context: Optional message history for context
            
        Returns:
            Tuple[str, str]: (provider, model) to use
        """
        # Check cache first
        cached_response = self.get_cached_response(query)
        if cached_response:
            return "cache", "cached"
        
        # Check budget limits
        if not self.check_budget_limit("openai"):
            if not self.check_budget_limit("anthropic"):
                if not self.check_budget_limit("deepseek"):
                    return "local", "local"
                return "deepseek", "deepseek-chat"
            return "anthropic", "claude-3-sonnet"
        
        # Default to OpenAI GPT-4 for best quality
        return "openai", "gpt-4"

    def generate_response(self, prompt: str, message_history: Optional[List[Dict[str, str]]] = None) -> str:
        """
        Generate a response using the appropriate API provider.
        
        Args:
            prompt: The user's query
            message_history: Optional message history for context
            
        Returns:
            str: The generated response
        """
        # Select optimal provider and model
        provider, model = self.select_optimal_provider(prompt, message_history)
        
        # Check cache first
        if provider == "cache":
            return self.get_cached_response(prompt)
        
        # Use local model if specified
        if provider == "local":
            from local_models import local_model_manager
            return local_model_manager.generate_response(prompt, message_history)
        
        try:
            import openai
            from anthropic import Anthropic
            import requests
            
            # Prepare the messages
            messages = []
            if message_history:
                messages.extend(message_history)
            messages.append({"role": "user", "content": prompt})
            
            # Generate response based on provider
            if provider == "openai":
                response = openai.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1000
                )
                response_text = response.choices[0].message.content
                
                # Track usage
                self.track_api_usage(
                    provider,
                    model,
                    response.usage.prompt_tokens,
                    response.usage.completion_tokens
                )
                
            elif provider == "anthropic":
                client = Anthropic()
                response = client.messages.create(
                    model=model,
                    max_tokens=1000,
                    messages=messages
                )
                response_text = response.content[0].text
                
                # Track usage (approximate token counts)
                self.track_api_usage(
                    provider,
                    model,
                    len(prompt.split()) * 1.3,  # Approximate tokens
                    len(response_text.split()) * 1.3
                )
                
            elif provider == "deepseek":
                # DeepSeek API implementation would go here
                # For now, fallback to local model
                from local_models import local_model_manager
                return local_model_manager.generate_response(prompt, message_history)
            
            # Cache the response
            self.cache_response(prompt, response_text, provider)
            
            return response_text
            
        except Exception as e:
            logging.error(f"Error generating response with {provider}: {e}")
            # Fallback to local model
            from local_models import local_model_manager
            return local_model_manager.generate_response(prompt, message_history)

# Create a singleton instance
api_manager = APIManager() 