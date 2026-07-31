from fastapi import FastAPI, HTTPException, Query
from src.models import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse,
    TotalResponse,
    CategoryTotalResponse,
    MonthlySummaryResponse,
)
from src.store import store
from datetime import date
from typing import Optional, List

app = FastAPI(title="Smart Expense Tracker API", version="1.0.0")


@app.post("/expenses", response_model=ExpenseResponse, status_code=201)
def add_expense(expense: ExpenseCreate):
    return store.add(expense)


@app.get("/expenses", response_model=List[ExpenseResponse])
def list_expenses(category: Optional[str] = None, search: Optional[str] = None):
    if category:
        result = store.filter_by_category(category)
    else:
        result = store.get_all()
    if search:
        result = [e for e in result if search.lower() in e.title.lower() or search.lower() in e.category.lower()]
    return result


@app.get("/expenses/total", response_model=TotalResponse)
def get_total():
    return TotalResponse(total=store.total())


@app.get("/expenses/total/by-category", response_model=List[CategoryTotalResponse])
def get_total_by_category():
    totals = store.total_by_category()
    return [CategoryTotalResponse(category=k, total=v) for k, v in totals.items()]


@app.get("/expenses/summary/monthly", response_model=List[MonthlySummaryResponse])
def get_monthly_summary(year: int = Query(..., ge=2000, le=2100), month: int = Query(..., ge=1, le=12)):
    summary = store.monthly_summary(year, month)
    return [MonthlySummaryResponse(month=f"{year}-{month:02d}", total=s["total"], count=s["count"]) for s in summary]


@app.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int):
    expense = store.get_by_id(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def update_expense(expense_id: int, data: ExpenseUpdate):
    updated = store.update(expense_id, data)
    if updated is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return updated


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    if not store.delete(expense_id):
        raise HTTPException(status_code=404, detail="Expense not found")
