from sqlalchemy import Column, DateTime, ForeignKey, Integer, func

from app.infrastructure.database.models import Base


class ReportAccessModel(Base):
    __tablename__ = "report_attachment_accesses"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(
        Integer,
        ForeignKey("diligence_reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    attachment_id = Column(
        Integer,
        ForeignKey("report_attachments.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id = Column(Integer, nullable=False)
    downloaded_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
