from datetime import datetime
from enum import StrEnum
from pydantic import BaseModel, Field

class SermonStatus(StrEnum):
    draft = "draft"
    uploaded = "uploaded"
    transcribing = "transcribing"
    transcribed = "transcribed"
    generating = "generating"
    ready_for_review = "ready_for_review"
    approved = "approved"
    failed = "failed"

class SermonCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    preacher_name: str | None = Field(default=None, max_length=160)
    sermon_date: datetime | None = None
    primary_scripture: str | None = Field(default=None, max_length=200)
    description: str | None = None

class SermonRead(BaseModel):
    id: str
    organisation_id: str
    title: str
    preacher_name: str | None
    status: SermonStatus
    created_at: datetime

class TranscriptSegment(BaseModel):
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    text: str
    speaker: str | None = None

class SermonTranscript(BaseModel):
    language: str | None = None
    segments: list[TranscriptSegment]

class SermonNoteSection(BaseModel):
    heading: str
    content: str
    source_segment_ids: list[str] = Field(default_factory=list)
    scripture_references: list[str] = Field(default_factory=list)

class GeneratedSermonNotes(BaseModel):
    title: str
    central_message: str
    primary_scripture: list[str]
    introduction: str
    main_points: list[SermonNoteSection]
    illustrations: list[str]
    practical_applications: list[str]
    conclusion: str
    discussion_questions: list[str]
    ai_additions: list[str] = Field(default_factory=list)


class SermonUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    preacher_name: str | None = Field(default=None, max_length=160)
    sermon_date: datetime | None = None
    primary_scripture: str | None = Field(default=None, max_length=200)
    description: str | None = None
