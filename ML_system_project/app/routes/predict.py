from fastapi import APIRouter, HTTPException, status, Depends, Query
from database.database import get_session
from services.crud import user as UserService
from services.crud import task as TaskService
from typing import Dict
import logging

# Configure logging
logger = logging.getLogger(__name__)

predict_router = APIRouter()

@predict_router.post('/create_task',
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="Create new task",
    description="Create new task and see magic of ML")
async def create_task(
    user_id: int = Query(..., description="User ID"),
    input_data: str = Query(..., description="Input data"),
    cost: float = Query(..., description="Task cost"),
    description: str = Query(None, description="Task description"),
    session=Depends(get_session)
) -> Dict[str, str]:
    try:
        user = UserService.get_user_by_id(user_id, session)
        if not user:
            logger.error(f"User error: {str(e)}")
            raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found")
        task = TaskService.create_task(user_id, input_data, 
                                       cost, description, session)
        if not task:
              raise HTTPException(
                  status_code=status.HTTP_400_BAD_REQUEST,
                  detail="Failed to create task (insufficient funds or other error)")
        return {"message": "Task created successfully"}
        
    except Exception as e:
        logger.error(f"Server error: {str(e)}")
        raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Server error")