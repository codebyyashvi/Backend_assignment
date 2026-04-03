from datetime import datetime
from fastapi import APIRouter, Depends, Query
from db.database import records_collection
from middleware.rbac import require_min_role
from schemas.common import UserRole
from schemas.record import CategoryTotal, DashboardSummaryResponse, RecordResponse, TrendPoint
from utils.helpers import serialize_mongo_document

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=DashboardSummaryResponse)
async def get_dashboard_summary(
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: dict = Depends(require_min_role(UserRole.ANALYST)),
) -> DashboardSummaryResponse:
    match_stage = {"owner_id": current_user["_id"], "is_deleted": False}
    if year is not None:
        match_stage["date"] = {
            "$gte": datetime(year, 1, 1).date(),
            "$lte": datetime(year, 12, 31).date(),
        }

    totals_pipeline = [
        {"$match": match_stage},
        {
            "$group": {
                "_id": "$type",
                "total": {"$sum": "$amount"},
            }
        },
    ]

    category_pipeline = [
        {"$match": match_stage},
        {
            "$group": {
                "_id": "$category",
                "total": {"$sum": "$amount"},
            }
        },
        {"$sort": {"total": -1}},
    ]

    trend_pipeline = [
        {"$match": match_stage},
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m",
                        "date": "$date",
                    }
                },
                "income": {
                    "$sum": {
                        "$cond": [{"$eq": ["$type", "income"]}, "$amount", 0]
                    }
                },
                "expense": {
                    "$sum": {
                        "$cond": [{"$eq": ["$type", "expense"]}, "$amount", 0]
                    }
                },
            }
        },
        {"$sort": {"_id": 1}},
    ]

    recent_cursor = records_collection().find(match_stage).sort("date", -1).limit(5)

    totals_result = [doc async for doc in records_collection().aggregate(totals_pipeline)]
    category_result = [doc async for doc in records_collection().aggregate(category_pipeline)]
    trend_result = [doc async for doc in records_collection().aggregate(trend_pipeline)]
    recent_result = [RecordResponse(**serialize_mongo_document(doc)) async for doc in recent_cursor]

    income = next((item["total"] for item in totals_result if item["_id"] == "income"), 0.0)
    expense = next((item["total"] for item in totals_result if item["_id"] == "expense"), 0.0)

    return DashboardSummaryResponse(
        total_income=income,
        total_expense=expense,
        net_balance=income - expense,
        category_totals=[
            CategoryTotal(category=item["_id"], total=item["total"]) for item in category_result
        ],
        recent_activity=recent_result,
        monthly_trends=[
            TrendPoint(period=item["_id"], income=item["income"], expense=item["expense"])
            for item in trend_result
        ],
    )
