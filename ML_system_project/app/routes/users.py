from fastapi import APIRouter, HTTPException, status, Depends
from database.database import get_session
from services.crud import user as UserService
from typing import Dict, List
import logging

# Configure logging
logger = logging.getLogger(__name__)

users_router = APIRouter()

@users_router.get('/history/{user_id}',
    status_code=status.HTTP_200_OK,
    summary="User History",
    description="user history sorted from recent to oldest")
async def history(user_id: int, session=Depends(get_session)) -> List[Dict]:
  
    try:
        user = UserService.get_user_by_id(user_id, session)
        if not user:
            logger.error("User error")
            raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found")

        history = UserService.get_user_history(user_id, session)
        return history

    except Exception as e:
        logger.error(f"User history error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User history not found")

@users_router.get('/{user_id}',
    status_code=status.HTTP_200_OK,
    response_model=Dict[str, str],
    summary="User profile",
    description="show user by user id")
async def show_user(user_id: int, session=Depends(get_session)) -> Dict[str, str]:
  
    try:
        user = UserService.get_user_by_id(user_id, session)
        if not user:
            logger.error("User error")
            raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found")

        user_profile = user.get_info()
        return {"user_id": str(user_profile["user_id"]),
                "username": user_profile["username"],
                "email": user_profile["email"],
                "balance": str(user_profile["balance"])}

    except Exception as e:
        logger.error(f"User error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found")

@users_router.delete('/{user_id}',
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="Delete user",
    description="delete user by user id")
async def delete_user(user_id: int, session=Depends(get_session)) -> Dict[str, str]:
  
    try:
        user = UserService.get_user_by_id(user_id, session)
        if not user:
            raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found")

        delete_user = UserService.delete_user(user_id, session)
        if delete_user:
            return {"message": f"User {user_id} has been deleted"}
        
    except Exception as e:
        logger.error(f"Server error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server error")