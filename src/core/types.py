from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

class Newsletter(BaseModel):
    """Represents a raw email newsletter."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source: str
    subject: str
    content: str
    received_at: datetime
    raw_data: Dict[str, Any] = Field(default_factory=dict)

class Story(BaseModel):
    """An atomic unit of news parsed from a newsletter."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    newsletter_id: str
    title: str
    summary: str
    url: Optional[str] = None
    content: Optional[str] = None # Full content if fetched
    source: Optional[str] = None # Sender name/email
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)

class Cluster(BaseModel):
    """A group of semantically similar stories."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    stories: List[Story]
    main_topic: str
    tags: List[str] = Field(default_factory=list)
    x: float = 0.0
    y: float = 0.0
    created_at: datetime = Field(default_factory=datetime.now)

class MasterSummary(BaseModel):
    """The final synthesized output for a cluster."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    cluster_id: str
    title: str
    takeaway: str
    angle_analysis: str
    stories: List[Story] # List of full Story objects
    tags: List[str] = Field(default_factory=list)
    x: float = 0.0
    y: float = 0.0
    created_at: datetime = Field(default_factory=datetime.now)
