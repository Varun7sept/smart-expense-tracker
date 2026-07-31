from pydantic import BaseModel, Field, ConfigDict
from datetime import date
from typing import Optional


class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: str = Field(..., min_length=1)
    date: date


class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    date: Optional[date] = None


class ExpenseResponse(BaseModel):
    id: int
    title: str
    amount: float
    category: str
    date: date

    model_config = ConfigDict(from_attributes=True)


class TotalResponse(BaseModel):
    total: float


class CategoryTotalResponse(BaseModel):
    category: str
    total: float


class MonthlySummaryResponse(BaseModel):
    month: str
    total: float
    count: int
    category: str
