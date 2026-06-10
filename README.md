# Citas

Aplicacion Android de compatibilidad de pareja con onboarding conversacional, analisis IA y motor de matching deterministico.

## Estructura

- `mobile/`: Expo React Native TypeScript.
- `backend/`: Django 5 + Django REST Framework + Celery.
- `infra/`: Nginx y configuracion de despliegue local.

## Arranque local con Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Servicios principales:

- API: `http://localhost:8000/api/v1/`
- Swagger: `http://localhost:8000/api/docs/`
- Flower: `http://localhost:5555/`

## Desarrollo backend sin Docker

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py runserver
```

## Desarrollo mobile

```powershell
cd mobile
npm install
npm run start
```

Configura `EXPO_PUBLIC_API_URL` en `mobile/.env` si tu API no corre en `http://localhost:8000/api/v1`.

## Seguridad y privacidad

El perfil generado es orientativo y no clinico. La app bloquea menores de 18, no diagnostica, no infiere rasgos sensibles no declarados y usa scores deterministas para el matching. OpenAI solo extrae estructura y redacta explicaciones breves.
