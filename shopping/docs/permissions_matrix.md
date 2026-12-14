# Macierz uprawnień API — Lista Zakupów

| Scenariusz | Użytkownik | Kod |
|---|---|---|
| POST /api/v1/products/ — tworzenie produktu | adam | 403 |
| GET /api/v1/shopping-lists/ — własne listy | adam | 200 |
| GET /api/v1/shopping-lists/ — bez tokena | anonim | 401 |
| GET /api/v1/shopping-lists/2/ — cudza lista | adam | 404 |