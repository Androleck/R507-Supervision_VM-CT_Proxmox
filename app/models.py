from datetime import datetime, timezone

from sqlmodel import SQLModel, Field


class Metric(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    cluster: str = Field(index=True)
    vmid: int = Field(index=True)
    name: str
    resource_type: str

    cpu_percent: float | None = None
    ram_percent: float | None = None
    disk_percent: float | None = None

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )
