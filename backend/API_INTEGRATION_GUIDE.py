"""
Project Flow Backend - API Integration Guide for Frontend

This module provides TypeScript/JavaScript examples for integrating with the backend.
"""

# API Configuration
BASE_URL = "http://localhost:8000/api"
WS_URL = "ws://localhost:8000"

# =============================================================================
# EXAMPLE: Python Client Integration
# =============================================================================

import requests
import json
from typing import Optional, Dict, Any

class ProjectFlowClient:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.session = requests.Session()
    
    def register(self, name: str, email: str, password: str) -> Dict[str, Any]:
        """Register a new user"""
        response = self.session.post(
            f"{self.base_url}/auth/register",
            json={"name": name, "email": email, "password": password}
        )
        return response.json()
    
    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Login and get JWT token"""
        response = self.session.post(
            f"{self.base_url}/auth/login",
            json={"email": email, "password": password}
        )
        data = response.json()
        self.token = data.get("access_token")
        self._set_auth_header()
        return data
    
    def _set_auth_header(self):
        """Set authorization header"""
        if self.token:
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})
    
    def get_current_user(self) -> Dict[str, Any]:
        """Get current user profile"""
        response = self.session.get(f"{self.base_url}/users/me")
        return response.json()
    
    def create_project(self, name: str, description: str = "") -> Dict[str, Any]:
        """Create a new project"""
        response = self.session.post(
            f"{self.base_url}/projects/",
            json={"name": name, "description": description, "status": "active"}
        )
        return response.json()
    
    def get_projects(self) -> Dict[str, Any]:
        """Get all projects"""
        response = self.session.get(f"{self.base_url}/projects/")
        return response.json()
    
    def create_task(self, project_id: str, name: str, **kwargs) -> Dict[str, Any]:
        """Create a new task"""
        task_data = {"name": name, "project_id": project_id, **kwargs}
        response = self.session.post(
            f"{self.base_url}/tasks/",
            json=task_data
        )
        return response.json()
    
    def update_task(self, task_id: str, **kwargs) -> Dict[str, Any]:
        """Update a task"""
        response = self.session.put(
            f"{self.base_url}/tasks/{task_id}",
            json=kwargs
        )
        return response.json()
    
    def generate_ai_tasks(self, project_id: str, prompt: str, count: int = 5) -> Dict[str, Any]:
        """Generate tasks using AI"""
        response = self.session.post(
            f"{self.base_url}/ai/generate-tasks",
            json={
                "project_id": project_id,
                "prompt": prompt,
                "number_of_tasks": count
            }
        )
        return response.json()

# =============================================================================
# USAGE EXAMPLES
# =============================================================================

if __name__ == "__main__":
    # Initialize client
    client = ProjectFlowClient()
    
    # Example 1: Register and Login
    print("1. Registering user...")
    client.register("John Doe", "john@example.com", "securepassword123")
    client.login("john@example.com", "securepassword123")
    print("✅ Logged in successfully!")
    
    # Example 2: Get current user
    print("\n2. Getting current user...")
    user = client.get_current_user()
    print(f"✅ Current user: {user['name']} ({user['email']})")
    
    # Example 3: Create project
    print("\n3. Creating project...")
    project = client.create_project(
        "Mobile App Development",
        "Build a React Native mobile app"
    )
    project_id = project['id']
    print(f"✅ Project created: {project['name']} (ID: {project_id})")
    
    # Example 4: Create task
    print("\n4. Creating task...")
    task = client.create_task(
        project_id,
        "Setup Authentication",
        priority="high",
        estimated_time="3 days"
    )
    print(f"✅ Task created: {task['name']}")
    
    # Example 5: Update task
    print("\n5. Updating task...")
    updated_task = client.update_task(
        task['id'],
        status="in-progress"
    )
    print(f"✅ Task updated: Status is now {updated_task['status']}")
    
    # Example 6: Generate AI tasks
    print("\n6. Generating tasks with AI...")
    ai_response = client.generate_ai_tasks(
        project_id,
        "Create a mobile app with user authentication, dashboard, and payment integration",
        count=5
    )
    print(f"✅ Generated {ai_response['total_generated']} tasks using AI!")
    
    # Example 7: List projects
    print("\n7. Listing all projects...")
    projects = client.get_projects()
    print(f"✅ Total projects: {len(projects)}")
    for p in projects:
        print(f"   - {p['name']} ({p['status']})")

# =============================================================================
# JAVASCRIPT/TYPESCRIPT CLIENT (for frontend)
# =============================================================================

"""
// api-client.ts - Example TypeScript client for React frontend

import axios, { AxiosInstance } from 'axios';

interface User {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  role: string;
  app_role: string;
}

interface Project {
  id: string;
  name: string;
  description?: string;
  status: string;
  progress: number;
}

interface Task {
  id: string;
  name: string;
  status: string;
  priority: string;
  project_id: string;
}

class ProjectFlowAPI {
  private client: AxiosInstance;
  private baseURL = 'http://localhost:8000/api';
  
  constructor() {
    this.client = axios.create({
      baseURL: this.baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    // Add token to headers if available
    const token = localStorage.getItem('access_token');
    if (token) {
      this.setToken(token);
    }
  }
  
  setToken(token: string) {
    this.client.defaults.headers.Authorization = `Bearer ${token}`;
    localStorage.setItem('access_token', token);
  }
  
  // Auth endpoints
  async register(name: string, email: string, password: string): Promise<User> {
    const response = await this.client.post('/auth/register', {
      name,
      email,
      password,
    });
    return response.data;
  }
  
  async login(email: string, password: string): Promise<{
    access_token: string;
    user: User;
  }> {
    const response = await this.client.post('/auth/login', {
      email,
      password,
    });
    this.setToken(response.data.access_token);
    return response.data;
  }
  
  // User endpoints
  async getCurrentUser(): Promise<User> {
    const response = await this.client.get('/users/me');
    return response.data;
  }
  
  // Project endpoints
  async getProjects(): Promise<Project[]> {
    const response = await this.client.get('/projects/');
    return response.data;
  }
  
  async createProject(name: string, description?: string): Promise<Project> {
    const response = await this.client.post('/projects/', {
      name,
      description,
      status: 'active',
    });
    return response.data;
  }
  
  // Task endpoints
  async getTasks(projectId: string): Promise<Task[]> {
    const response = await this.client.get(`/tasks/project/${projectId}`);
    return response.data;
  }
  
  async createTask(projectId: string, name: string, priority = 'medium'): Promise<Task> {
    const response = await this.client.post('/tasks/', {
      name,
      project_id: projectId,
      priority,
    });
    return response.data;
  }
  
  async updateTask(taskId: string, updates: Partial<Task>): Promise<Task> {
    const response = await this.client.put(`/tasks/${taskId}`, updates);
    return response.data;
  }
  
  // AI endpoints
  async generateAITasks(projectId: string, prompt: string, count = 5) {
    const response = await this.client.post('/ai/generate-tasks', {
      project_id: projectId,
      prompt,
      number_of_tasks: count,
    });
    return response.data;
  }
}

export default new ProjectFlowAPI();

// Usage in React component:
import api from './api-client';
import { useEffect, useState } from 'react';

function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  
  useEffect(() => {
    const loadProjects = async () => {
      try {
        const data = await api.getProjects();
        setProjects(data);
      } catch (error) {
        console.error('Failed to load projects:', error);
      }
    };
    
    loadProjects();
  }, []);
  
  return (
    <div>
      {projects.map(project => (
        <div key={project.id}>
          <h3>{project.name}</h3>
          <p>{project.description}</p>
          <span>{project.progress}% complete</span>
        </div>
      ))}
    </div>
  );
}
"""
