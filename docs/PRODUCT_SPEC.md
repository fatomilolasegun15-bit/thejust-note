# Product specification

## Product
TheJust Note is a multi-tenant web application for churches and ministry organisations. It turns live or uploaded sermon audio into transcripts and structured, editable sermon notes.

## Roles
- Platform administrator: manages platform-level settings, organisations and usage.
- Organisation owner/admin: manages church profile, members, roles, billing and sermon access.
- Pastor/minister: creates sermons, records or uploads audio, generates notes and edits their own work.
- Editor/reviewer: reviews, edits and approves notes.
- Member/reader: views and downloads published notes where permitted.

## MVP workflows
1. An organisation owner creates a church workspace.
2. The owner invites pastors and editors.
3. A pastor creates a sermon record and starts a browser recording or uploads audio.
4. The API stores audio in private object storage and queues a transcription job.
5. The transcription worker produces timestamped transcript segments.
6. The pastor reviews uncertain transcript sections.
7. The note-generation worker creates structured notes grounded in the transcript.
8. The pastor edits, saves and submits the notes for review.
9. An editor approves and publishes the notes to the organisation library.
10. Authorised users search and export notes.

## Note structure
- Sermon title, preacher, date, venue and primary text
- Central message and sermon objective
- Introduction
- Main points and subpoints
- Supporting scripture references
- Illustrations and testimonies
- Practical applications
- Conclusion
- Reflection/discussion questions
- Transcript-linked source references
- Separate AI-added context, clearly labelled

## Non-functional requirements
- Tenant isolation on every organisation-owned record and object.
- Role-based access control and audit logs.
- Private audio storage with short-lived signed download URLs.
- Upload size, duration and quota limits.
- Retryable asynchronous jobs with status and failure reasons.
- Encryption in transit and at rest.
- Data retention and deletion controls for church administrators.
- Transcript and generated-note version history.
- Accessibility and responsive layouts.

## Acceptance criteria
- A user can create a sermon and upload supported audio.
- Upload progress and processing status are visible.
- Transcripts preserve timestamps and speaker labels when available.
- Generated notes distinguish preacher-supported content from AI-added material.
- Users can edit, save, version and approve notes.
- Users only access records belonging to their organisation and permitted role.
- Exported documents preserve headings, scripture references and attribution.
