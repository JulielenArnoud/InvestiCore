from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class DiligenceReportExpenseModel(Base):
    __tablename__ = "diligence_report_expenses"
    __table_args__ = (UniqueConstraint("report_id", "expense_id"),)

    report_id = Column(Integer, ForeignKey("diligence_reports.id", ondelete="CASCADE"), primary_key=True)
    expense_id = Column(Integer, ForeignKey("expenses.id"), primary_key=True)
    expense = relationship("ExpenseModel")


class DiligenceReportModel(Base):
    __tablename__ = "diligence_reports"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, unique=True)
    investigator_id = Column(Integer, nullable=False, index=True)
    content = Column(Text, nullable=False)
    status = Column(String(32), nullable=False, index=True)
    submitted_at = Column(DateTime(timezone=True), nullable=False)
    review_comment = Column(Text, nullable=True)

    task = relationship("TaskModel", back_populates="diligence_report")
    attachments = relationship(
        "ReportAttachmentModel", back_populates="report", cascade="all, delete-orphan"
    )
    review_events = relationship(
        "ReportReviewModel", back_populates="report", cascade="all, delete-orphan",
        order_by="ReportReviewModel.created_at",
    )
    expense_links = relationship(
        "DiligenceReportExpenseModel", cascade="all, delete-orphan"
    )
