import os
from urllib.parse import quote_plus

import boto3
from dotenv import load_dotenv

load_dotenv()

def get_db_uri():

    DB_HOST = os.getenv("DB_HOST")
    DB_NAME = os.getenv("DB_NAME")
    DB_PORT = os.getenv("DB_PORT")
    DB_REGION = os.getenv("DB_REGION")
    DB_USER = os.getenv("DB_USER")

    TOKEN = boto3.client(
        "rds", 
        region_name=DB_REGION,
    ).generate_db_auth_token(
        DBHostname=DB_HOST, 
        Port=DB_PORT, 
        DBUsername=DB_USER, 
        Region=DB_REGION,
    )

    ENCODED_TOKEN = quote_plus(TOKEN)

    DB_URI = f"postgresql://{DB_USER}:{ENCODED_TOKEN}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode=require"

    return DB_URI