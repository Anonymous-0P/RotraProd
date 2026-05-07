# Flutter to Django Request Flow Report

## Overview
The Flutter app communicates with the Django backend through a shared HTTP client layer. Requests are not written directly inside UI widgets in most cases. Instead, the flow is:

UI or bloc event -> repository -> remote datasource -> Dio client -> Django API

## Core Flutter Files

### Shared network client
- [lib/core/network/dio_client.dart](../lib/core/network/dio_client.dart)
- Creates the shared `Dio` instance.
- Sets the base URL.
- Adds the JWT token automatically to protected requests.
- Exposes the HTTP methods used by the app: `get`, `post`, `put`, `patch`, and `delete`.

### Base URL configuration
- [lib/core/network/constants.dart](../lib/core/network/constants.dart)
- Stores the backend base URL used by `DioClient`.

### API endpoint definitions
- [lib/core/network/endpoints.dart](../lib/core/network/endpoints.dart)
- Central place for Django route paths such as login, profile, loads, and dashboard counts.

## Feature Datasource Files

### Authentication
- [lib/features/auth/data/datasource/auth_remote_datasource.dart](../lib/features/auth/data/datasource/auth_remote_datasource.dart)
- Handles login and profile fetch calls.

### Loads and trips
- [lib/features/loads/data/datasource/loads_remote_datasource.dart](../lib/features/loads/data/datasource/loads_remote_datasource.dart)
- Handles loads, trips, status updates, uploads, filters, and dashboard API calls.

### Vehicles
- [lib/features/vehicles/data/datasource/vehicle_remote_data_source.dart](../lib/features/vehicles/data/datasource/vehicle_remote_data_source.dart)
- Handles vehicle-related requests such as fetching vehicle types.

## Call Chain Example
A typical request starts from a screen or bloc event, then moves through repository and datasource layers before reaching the backend.

Example:
- [lib/features/auth/presentation/bloc/auth_bloc.dart](../lib/features/auth/presentation/bloc/auth_bloc.dart)
- This bloc triggers profile fetching and login-related actions.
- The bloc calls the repository, which calls the remote datasource.
- The remote datasource uses `DioClient` to call Django endpoints.

## Django Backend Side
The Django backend routes are defined in:
- [rotra_logistics/urls.py](../rotra_logistics/urls.py)

This file maps:
- `admin/` for the admin site
- `api/` for API endpoints
- `''` for the main Django app routes

## Notes
- Requests to protected endpoints include the `Authorization: Bearer <token>` header automatically.
- Public endpoints such as login and registration skip token attachment.
- The backend base URL must match the environment being used, such as local development or deployed server.
