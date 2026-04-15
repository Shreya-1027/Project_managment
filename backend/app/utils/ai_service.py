try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    
from app.config.config import get_settings
from typing import List
from app.schemas import TaskCreate, TaskPriority, AppRole
import json

settings = get_settings()


class GroqAIService:
    def __init__(self):
        if not GROQ_AVAILABLE:
            raise RuntimeError("Groq package not installed. Install with: pip install groq")
        self.client = Groq(api_key=settings.groq_api_key)
        self.model = settings.groq_model

    def generate_tasks(
        self,
        prompt: str,
        num_tasks: int = 5,
        suggested_role: AppRole = None
    ) -> List[dict]:
        """Generate tasks using Groq Llama 3 AI"""
        try:
            system_message = f"""You are a project management AI assistant. 
            Generate {num_tasks} detailed tasks based on the user's project description.
            Each task should have:
            - name: Clear, actionable task name
            - description: Detailed description
            - priority: 'low', 'medium', 'high', or 'urgent'
            - estimated_time: e.g., "2 days", "4 hours"
            - suggested_role: One of 'manager', 'team-leader', or 'developer'
            
            Return ONLY a valid JSON array with task objects. No additional text."""

            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                system=system_message,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse the response
            response_text = message.content[0].text
            
            # Try to extract JSON from the response
            tasks_data = json.loads(response_text)
            
            if not isinstance(tasks_data, list):
                tasks_data = [tasks_data]

            # Validate and format tasks
            validated_tasks = []
            for task_data in tasks_data[:num_tasks]:
                validated_task = {
                    "name": task_data.get("name", "Untitled Task"),
                    "description": task_data.get("description", ""),
                    "priority": task_data.get("priority", TaskPriority.MEDIUM),
                    "estimated_time": task_data.get("estimated_time", "1 day"),
                    "suggested_role": task_data.get("suggested_role", suggested_role or AppRole.DEVELOPER),
                    "is_milestone": False,
                    "status": "draft"
                }
                validated_tasks.append(validated_task)

            return validated_tasks

        except Exception as e:
            raise Exception(f"Error generating tasks with AI: {str(e)}")

    def generate_task_description(self, task_name: str) -> str:
        """Generate detailed description for a task"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                system="You are a project management expert. Generate a detailed, actionable description for the given task.",
                messages=[
                    {"role": "user", "content": f"Generate a detailed description for this task: {task_name}"}
                ]
            )
            return message.content[0].text
        except Exception as e:
            raise Exception(f"Error generating description: {str(e)}")


# Singleton instance
_ai_service = None


def get_ai_service():
    global _ai_service
    if _ai_service is None:
        _ai_service = GroqAIService()
    return _ai_service
