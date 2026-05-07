# Flutter to Django Block Diagram

```mermaid
flowchart TB
  subgraph Flutter App
    UI[UI Screens]
    BLOC[BLoC / State Management]
    REPO[Repository Layer]
    DS[Remote Datasource]
    CLIENT[DioClient]
  end

  subgraph Local Storage
    TOKEN[Flutter Secure Storage\nJWT Tokens]
    ENV[API_IMAGE_URL / Constants]
  end

  subgraph Django Backend
    API[API Endpoints\n/login/ /loads/ /vendor/profile/]
    ADMIN[Admin Pages\n/admin/]
    STATIC[Static & Media Files\n/static/ /media/]
  end

  UI --> BLOC --> REPO --> DS --> CLIENT --> API
  CLIENT --> TOKEN
  CLIENT --> ENV
  API --> ADMIN
  API --> STATIC

  classDef app fill:#e0f2fe,stroke:#0284c7,stroke-width:1px,color:#0f172a;
  classDef storage fill:#ecfdf5,stroke:#16a34a,stroke-width:1px,color:#0f172a;
  classDef backend fill:#fff7ed,stroke:#f97316,stroke-width:1px,color:#0f172a;

  class UI,BLOC,REPO,DS,CLIENT app;
  class TOKEN,ENV storage;
  class API,ADMIN,STATIC backend;
```

## Key Idea
The Flutter app sends requests through the network layer, which adds the backend URL and JWT token before reaching Django.
