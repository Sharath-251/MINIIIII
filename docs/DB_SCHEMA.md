# MediLens Database Schema

```mermaid
erDiagram
    USERS ||--o{ REPORTS : owns
    USERS ||--o{ STORED_FILES : owns
    USERS ||--o{ SHARE_LINKS : creates
    USERS ||--o| DOCTOR_PROFILES : has
    USERS ||--o{ ACCESS_GRANTS : grants
    USERS ||--o{ DOCTOR_NOTES : writes
    USERS ||--o{ MESSAGES : sends
    USERS ||--o{ APPOINTMENT_REQUESTS : requests
    REPORTS ||--o{ STORED_FILES : has
    REPORTS ||--o{ CHAT_MESSAGES : has
    REPORTS ||--o{ ACCESS_GRANTS : scoped_to
    REPORTS ||--o{ DOCTOR_NOTES : annotated_by
    REPORTS ||--o{ DOCTOR_ACCESS_LOGS : audited_by
    SHARE_LINKS ||--o{ ACCESS_LOGS : records

    USERS {
        int id PK
        string email UK
        string password_hash
        string role
        bytes wrapped_dek
        datetime created_at
    }

    REPORTS {
        int id PK
        int owner_id FK
        date report_date
        string report_type
        string hospital_name
        string doctor_name
        string language
        bytes encrypted_extracted_data
        bytes encrypted_explanation
        datetime created_at
    }

    STORED_FILES {
        int id PK
        int owner_id FK
        int report_id FK
        string filename
        string content_type
        bytes encrypted_blob
        datetime created_at
    }

    CHAT_MESSAGES {
        int id PK
        int report_id FK
        string sender
        bytes encrypted_content
        datetime created_at
    }

    SHARE_LINKS {
        int id PK
        int owner_id FK
        string token_hash UK
        string pin_hash
        text scope_report_ids
        datetime expires_at
        bool revoked
        datetime created_at
    }

    ACCESS_LOGS {
        int id PK
        int share_link_id FK
        datetime accessed_at
        string ip_address
        string user_agent
    }
```
