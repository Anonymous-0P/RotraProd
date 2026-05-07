# Flutter to Django Request Flow Diagram

```mermaid
flowchart TB
  UI[Flutter Screen / UI]
  BLOC[BLoC / State Management]
  REPO[Repository]
  DS[Remote Datasource]
  CLIENT[DioClient]
  DJANGO[Django Backend API]

  UI --> BLOC --> REPO --> DS --> CLIENT --> DJANGO

  CLIENT -->|adds JWT for protected requests| JWT[(Flutter Secure Storage)]
  CLIENT -->|base URL from environment| ENV[(API_IMAGE_URL / constants)]

  DJANGO -->|API routes| AUTH[/api/login/\n/api/register/\n/api/vendor/profile/\n/api/loads/\n/api/vendor/dashboard/counts/]
  DJANGO -->|admin + static files| ADMIN[/admin/ + /static/ + /media/]

  classDef box fill:#f8fafc,stroke:#334155,stroke-width:1px,color:#0f172a;
  classDef db fill:#ecfeff,stroke:#0891b2,stroke-width:1px,color:#0f172a;
  classDef note fill:#fff7ed,stroke:#f97316,stroke-width:1px,color:#0f172a;

  class UI,BLOC,REPO,DS,CLIENT,DJANGO box;
  class JWT,ENV db;
  class AUTH,ADMIN note;
```

## Key idea
The app does not call Django directly from the screen in most cases. The request goes through the network layer, which adds the backend URL and JWT token automatically before sending the request.
