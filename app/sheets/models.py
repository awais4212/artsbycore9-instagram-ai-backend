from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator

# The order here is the column order in the Google Sheet. Do not change it.
COLUMNS = [
    "Business Name",
    "Instagram URL",
    "Post URL",
    "Caption",
    "Posted Date",
    "Country",
    "Service Needed",
    "Opportunity",
    "Public Business Email",
    "Website",
    "Lead Score",
    "Status",
]


class Status(str, Enum):
    NEW = "New"
    QUALIFIED = "Qualified"
    CONTACTED = "Contacted"


class Lead(BaseModel):
    """One lead. A field we could not find stays empty; nothing is guessed."""

    model_config = ConfigDict(str_strip_whitespace=True)

    business_name: str = ""
    instagram_url: str = ""
    post_url: str = ""
    caption: str = Field(default="", max_length=5000)
    posted_date: date | None = None
    country: str = ""
    service_needed: str = ""
    opportunity: str = ""
    public_business_email: str = ""
    website: str = ""
    lead_score: int = Field(ge=1, le=100)
    status: Status = Status.NEW

    @model_validator(mode="after")
    def needs_a_link(self):
        if not (self.instagram_url or self.post_url):
            raise ValueError("A lead needs an Instagram URL or a Post URL")
        return self

    def to_row(self) -> list:
        return [
            self.business_name,
            self.instagram_url,
            self.post_url,
            self.caption,
            self.posted_date.isoformat() if self.posted_date else "",
            self.country,
            self.service_needed,
            self.opportunity,
            self.public_business_email,
            self.website,
            self.lead_score,
            self.status.value,
        ]
