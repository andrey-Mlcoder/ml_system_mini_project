from fastapi import APIRouter, HTTPException, status, Depends, Query
from database.database import get_session
from services.crud import user as UserService
from services.crud import balance as BalanceService
from typing import Dict
import logging

# Configure logging
logger = logging.getLogger(__name__)

balance_router = APIRouter()

@balance_router.get('/current_balance/{user_id}',
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="Current user balance",
    description="Get balance by user id")
async def current_balance(user_id: int, session=Depends(get_session)) -> Dict[str, str]:
    try:
        balance = BalanceService.get_balance_by_user_id(user_id, session)
        
        return {"user_id": str(user_id),
                "amount": str(balance.amount),
                "message": "Balance retrieved successfully"}
        
    except Exception as e:
        logger.error(f"Balance error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Balance not found")

@balance_router.post('/add_balance',
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="Add credits to user balance")
async def add_balance(
    user_id: int = Query(..., description="User ID"),
    amount: float = Query(..., description="Amount to add"),
    session=Depends(get_session)
) -> Dict[str, str]:
    try:
        updated_balance = UserService.add_balance(user_id, amount, session)
        if updated_balance:
            return {"message": "Balance updated successfully",
                    "user_id": str(user_id),
                    "new_balance": str(updated_balance.amount)}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update balance or user not found")
        
    except Exception as e:
        logger.error(f"Balance error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Add balance error")

@balance_router.post('/spend_balance',
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="Spend credits to user task")
async def spend_balance(user_id: int = Query(..., description="User ID"),
    amount: float = Query(..., description="Amount to add"), session=Depends(get_session)) -> Dict[str, str]:
    try:
        updated_balance = BalanceService.spend(user_id, amount, session)
        if updated_balance:
            return {"message": "Balance spent successfully",
                    "user_id": str(user_id),
                    "new_balance": str(updated_balance.amount)}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient funds or user not found")
        
    except Exception as e:
        logger.error(f"Balance error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Spend balance error")