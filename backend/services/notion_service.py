from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime
import json

router = APIRouter(tags=["tasks"])

class TaskRequest(BaseModel):
    description: str
    priority: str = "medium"

# Mock task data
MOCK_TASKS = [
    {
        'id': '1',
        'title': 'Complete project proposal',
        'description': 'Draft and review the Q2 project proposal',
        'priority': 'high',
        'status': 'in_progress',
        'due_date': '2025-08-10',
        'created_at': '2025-08-01T10:00:00Z'
    },
    {
        'id': '2',
        'title': 'Review marketing materials',
        'description': 'Review and approve new marketing campaign materials',
        'priority': 'medium',
        'status': 'pending',
        'due_date': '2025-08-08',
        'created_at': '2025-08-02T14:30:00Z'
    }
]

@router.post("/create")
async def create_task(task_request: TaskRequest):
    """Create new task with AI breakdown"""
    try:
        # Mock task breakdown - will be replaced with AI agent
        subtasks = [
            f"Research and gather requirements for: {task_request.description}",
            f"Draft initial version of: {task_request.description}",
            f"Review and refine: {task_request.description}",
            f"Finalize and submit: {task_request.description}"
        ]
        
        new_task = {
            'id': str(len(MOCK_TASKS) + 1),
            'title': task_request.description[:50] + "..." if len(task_request.description) > 50 else task_request.description,
            'description': task_request.description,
            'priority': task_request.priority,
            'status': 'pending',
            'subtasks': subtasks,
            'created_at': datetime.now().isoformat(),
            'message': 'Task breakdown agent in development'
        }
        
        MOCK_TASKS.append(new_task)
        
        return {
            'success': True,
            'task': new_task
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/today")
async def get_today_tasks():
    """Get today's prioritized task list"""
    try:
        return {
            'success': True,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'tasks': MOCK_TASKS,
            'message': 'Task prioritization agent coming soon!'
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/progress")
async def get_progress_summary():
    """Get weekly progress summary"""
    try:
        total_tasks = len(MOCK_TASKS)
        completed_tasks = len([t for t in MOCK_TASKS if t['status'] == 'completed'])
        in_progress_tasks = len([t for t in MOCK_TASKS if t['status'] == 'in_progress'])
        
        return {
            'success': True,
            'summary': {
                'total_tasks': total_tasks,
                'completed': completed_tasks,
                'in_progress': in_progress_tasks,
                'completion_rate': f"{(completed_tasks/total_tasks)*100:.1f}%" if total_tasks > 0 else "0%"
            },
            'tasks': MOCK_TASKS,
            'message': 'Progress tracking agent in development'
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))