# Flutter to Django Request Flow Summary

Flutter requests to the Django backend are handled through a shared `DioClient`, not directly inside the UI.

## Request Path
`screen/bloc -> repository -> remote datasource -> DioClient -> Django API`

## Main Flutter Files
- [lib/core/network/dio_client.dart](../lib/core/network/dio_client.dart): creates the HTTP client, sets headers, and sends requests.
- [lib/core/network/constants.dart](../lib/core/network/constants.dart): defines the backend base URL.
- [lib/core/network/endpoints.dart](../lib/core/network/endpoints.dart): stores API route paths.
- [lib/features/auth/data/datasource/auth_remote_datasource.dart](../lib/features/auth/data/datasource/auth_remote_datasource.dart): login and profile requests.
- [lib/features/loads/data/datasource/loads_remote_datasource.dart](../lib/features/loads/data/datasource/loads_remote_datasource.dart): loads, trips, uploads, filters, and dashboard requests.
- [lib/features/vehicles/data/datasource/vehicle_remote_data_source.dart](../lib/features/vehicles/data/datasource/vehicle_remote_data_source.dart): vehicle-related requests.

## Backend File
- [rotra_logistics/urls.py](../rotra_logistics/urls.py): maps `admin/`, `api/`, and app routes.

## Key Point
Protected requests automatically attach the JWT token as `Authorization: Bearer <token>`, while public endpoints like login and register skip authentication.
