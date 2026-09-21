1. Ensure virtual environment is set up

2. Install FastAPI

pip install fastapi

3. Install Uvicorn

pip install "uvicorn[standard]"

4. Install pydantic-settings

pip install pydantic-settings

5. For modules in the database layer, install sqlalchemy, alembic, and pymysql

pip install sqlalchemy alembic pymysql

6. Activate alembic

alembic init alembic

#Uvicorn

1. To run uvicorn from repo root:

uvicorn backend.main:app --reload

#Database

1. To run database.py

python -m backend.database