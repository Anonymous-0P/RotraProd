# Rotra Logistics Backend

This project is a Django-based logistics platform backend for managing loads, trips, vendors, vehicles, drivers, documents, OTP login, and notifications.

## Tech Stack Block Diagram

```mermaid
flowchart TB
    U[Users\nAdmin | Traffic Person | Vendor] --> C[Client Apps\nWeb Admin | Mobile App]
    C --> API[Django + Django REST Framework\nAPI Layer]

    API --> AUTH[Authentication\nSimpleJWT (Access/Refresh Tokens)]
    API --> BL[Business Logic\nLoads, Trips, Drivers, Vehicles, Payments]
    API --> DB[(PostgreSQL Database)]
    API --> MEDIA[Media Storage\nLR, POD, Driver Docs, Profile Images]

    API --> OTP[OTP Integration\nFast2SMS]
    API --> PUSH[Push Notifications\nFirebase Cloud Messaging]

    BL --> CELERY[Celery Workers\nAsync + Scheduled Jobs]
    CELERY --> REDIS[(Redis Broker/Result Backend)]
    CELERY --> DB

    G[Gunicorn] --> API
```

## App Architecture Block Diagram

```mermaid
flowchart LR
    CORE[rotra_logistics/\nProject Config\nsettings.py, urls.py, celery.py] --> APIAPP[api_app/\nVendor-facing API\nAuth, loads, trips, uploads, profile]
    CORE --> LOGAPP[logistics_app/\nCore Domain\nModels, admin logic, notifications, tasks]

    APIAPP --> SER[serializers.py\nRequest/response validation]
    APIAPP --> VIEWS[views.py\nREST endpoints + workflow orchestration]
    APIAPP --> MW[middleware.py\nBlocked user checks + API request handling]
    APIAPP --> PERM[permissions.py\nIsNotBlocked, endpoint-level access]
    APIAPP --> UTILS[utils.py\nOTP generation + SMS integration]

    LOGAPP --> MODELS[models.py\nUsers, Loads, Requests, Trips, Payments]
    LOGAPP --> TASKS[tasks.py\nPeriodic and background jobs]
    LOGAPP --> NOTIF[notifications.py\nPush + in-app notification logic]
    LOGAPP --> V2[views.py / trip.py\nAdmin and trip management workflows]

    APIAPP --> MODELS
    VIEWS --> DB[(PostgreSQL)]
    MODELS --> DB
    TASKS --> REDIS[(Redis)]
```

## What Each Technology Does

- Django: Main backend framework, URL routing, ORM, settings, admin integration.
- Django REST Framework: API layer for authentication, load/trip workflows, and vendor operations.
- SimpleJWT: Stateless token authentication using access and refresh tokens.
- PostgreSQL: Persistent relational database for users, trips, requests, and payment records.
- Celery: Background task execution and scheduled automation.
- Redis: Queue broker/result backend used by Celery workers.
- Firebase Cloud Messaging: Push notification delivery for app users.
- Fast2SMS: OTP delivery for login and password reset flows.
- Gunicorn: Production WSGI server to run the Django app.

## Key Functional Flows

- Authentication: Login with phone/password and OTP flows.
- Trip Lifecycle: Requested -> confirmed -> loading -> in-transit -> unloading -> POD stages -> closure.
- Vendor Operations: Vehicle/driver management, load requests, LR/POD upload, profile updates.
- Financial Tracking: Payments and holding charges against trip/load records.
- Notifications: Status-based push/in-app notifications for trip events.

