from pymongo import MongoClient
import os
from dotenv import load_dotenv
import threading
import time

load_dotenv()

# Determine certificate path and TLS usage
if os.getenv("STAGE") == "local":
    file_name = "ca-certificate.crt"
    use_tls = os.getenv("MONGO_URI") != "mongodb://localhost:27017/"
else:
    file_name = "/etc/ssl/ca-certificate.crt"
    use_tls = True

# Initialize MongoDB client
if use_tls:
    client = MongoClient(
        os.getenv("MONGO_URI"),
        tls=True,
        tlsCAFile=file_name,
    )
else:
    client = MongoClient(os.getenv("MONGO_URI"))

# Force connection on startup
try:
    client.admin.command("ping")
    print("✅ MongoDB connection successful on startup")
except Exception as e:
    print(f"❌ MongoDB connection failed on startup: {e}")
    raise e


# Start a keep-alive thread
def keep_connection_alive():
    while True:
        try:
            client.admin.command("ping")
            print("🔁 MongoDB keep-alive ping successful")
        except Exception as e:
            print(f"⚠️ MongoDB keep-alive ping failed: {e}")
        time.sleep(300)  # ping every 5 minutes


threading.Thread(target=keep_connection_alive, daemon=True).start()

# Access the database
db = client[os.getenv("MONGO_DB", "score_db")]
daily_sun_db = client[os.getenv("DAILY_SUN_DB", "daily_sun_db")]


def setup_database_indexes():
    """Set up MongoDB indexes for optimal query performance"""
    from pymongo.errors import DuplicateKeyError, OperationFailure

    try:
        game_collection = db["game"]

        # Create single field indexes for commonly queried fields
        game_collection.create_index([("sport", 1)], background=True)
        game_collection.create_index([("date", 1)], background=True)
        game_collection.create_index([("gender", 1)], background=True)
        game_collection.create_index([("city", 1)], background=True)
        game_collection.create_index([("event_id", 1)], unique=True, sparse=True, background=True)

        # Create compound indexes for common query combinations
        game_collection.create_index([("sport", 1), ("gender", 1)], background=True)

        # Index for sorting operations
        game_collection.create_index([("date", -1)], background=True)

        try:
            game_collection.create_index(
                [
                    ("sport", 1),
                    ("gender", 1),
                    ("date", 1),
                    ("opponent_id", 1),
                    ("city", 1),
                    ("state", 1),
                    ("location", 1),
                ],
                unique=True,
                background=True
            )
        except (DuplicateKeyError, OperationFailure) as e:
            print(f"Warning: Could not create unique index due to existing duplicates: {e}")

        # Additional index for tournament games (without opponent_id)
        game_collection.create_index(
            [
                ("sport", 1),
                ("gender", 1),
                ("date", 1),
                ("city", 1),
                ("state", 1),
            ],
            background=True
        )

        # JWT blocklist: fast lookup by jti
        db["token_blocklist"].create_index([("jti", 1)], background=True)
        # Account deletion revokes all tokens for the deleted user.
        db["token_blocklist"].create_index([("user_id", 1)], background=True)

        # Reports are read newest-first and can optionally be associated with a
        # sport. Reports are anonymous by design.
        db["reports"].create_index([("created_at", -1)], background=True)
        db["reports"].create_index([("sport", 1)], background=True)

        # One application user may be linked to only one Firebase account.
        try:
            db["users"].create_index(
                [("firebase_uid", 1)],
                unique=True,
                sparse=True,
                background=True,
            )
        except (DuplicateKeyError, OperationFailure) as err:
            raise RuntimeError(
                "Cannot start: the unique users.firebase_uid index could not be "
                "created. Reconcile duplicate Firebase UIDs first."
            ) from err

        print("✅ MongoDB indexes created successfully")
    except Exception as e:
        print(f"❌ Failed to create MongoDB indexes: {e}")
        raise e


setup_database_indexes()
