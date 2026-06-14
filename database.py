

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-95e7e3ce64e4468d90db1f244980ce98-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0NDY2OTEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNjdmLTQwMDEtNzQ0YS1hNmNkLTc0MGFjOTAxZWZkNyJdfSwicnciOnsibnMiOlsiMDE5ZWM2N2YtNDAwMS03NDRhLWE2Y2QtNzQwYWM5MDFlZmQ3Il19fSwicmlkIjoiZjhiOTkzNTAtYWNiMi00NWNjLWI4MDUtNGY2Yzk2ZjczN2M5In0.uQ2s-dNeyRHmCfw9Jd7N4hTPHvqbHHpAaJ8oaiob9_pj2w-V9pAbyBwNLggtToJybXzw49kydAr2Tpp3AbZSBQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

