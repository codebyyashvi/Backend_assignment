from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator
from schemas.common import RecordType

class RecordBase(BaseModel):
    amount: float = Field(gt=0)
    type: RecordType
    category: str = Field(min_length=2, max_length=60)
    date: date
    notes: Optional[str] = Field(default=None, max_length=300)

class RecordCreate(RecordBase):
    pass

class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(default=None, min_length=2, max_length=60)
    date: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=300)

class RecordResponse(RecordBase):
    model_config = ConfigDict(populate_by_name=True)
    id: str = Field(alias="_id")
    owner_id: str
    created_at: datetime
    updated_at: datetime
    is_deleted: bool = False
    deleted_at: Optional[datetime] = None

class RecordFilterParams(BaseModel):
    type: Optional[RecordType] = None
    category: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    @field_validator("end_date")
    @classmethod
    def validate_date_range(cls, end_date: Optional[date], info):
        start_date = info.data.get("start_date")
        if start_date and end_date and end_date < start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return end_date

class CategoryTotal(BaseModel):
    category: str
    total: float

class TrendPoint(BaseModel):
    period: str
    income: float
    expense: float

class DashboardSummaryResponse(BaseModel):
    total_income: float
    total_expense: float
    net_balance: float
    category_totals: list[CategoryTotal]
    recent_activity: list[RecordResponse]
    monthly_trends: list[TrendPoint]
