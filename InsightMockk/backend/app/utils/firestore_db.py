import firebase_admin
from firebase_admin import credentials, firestore
import os

db = None

def init_firestore():
    global db
    try:
        # Check if we have credentials file path or default
        cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH")
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            db = firestore.client()
            print("Firestore initialized successfully.")
        else:
             # Try default (if env vars are handled by Google Cloud environment)
            try:
                firebase_admin.get_app()
                db = firestore.client()
            except ValueError:
                 # Not initialized yet
                 # If no explicit creds, we might be in a local env without setup.
                 # WARN: Proceeding with In-Memory Mock DB for Demo stability.
                 print("Firestore credentials not found. Using Mock DB.")
                 db = MockFirestore()

    except Exception as e:
        print(f"Firestore init failed: {e}. Using Mock DB.")
        db = MockFirestore()

class MockFirestore:
    def __init__(self):
        self.data = {
            "users": {
                "demo@test.com": {
                    "uid": "demo_user_123",
                    "email": "demo@test.com",
                    "mastery": {
                        "Sliding Window": 20,
                        "Two Pointers": 40
                    },
                    "weaknesses": ["Sliding Window"]
                }
            }
        }
    
    def collection(self, name):
        return MockCollection(self.data.get(name, {}))

class MockCollection:
    def __init__(self, data):
        self.data = data
        
    def document(self, doc_id):
        return MockDocument(self.data.get(doc_id, {}), doc_id)
        
    def add(self, doc_data):
        print(f"MockDB: Added document: {doc_data}")
        return None, None

class MockDocument:
    def __init__(self, data, doc_id):
        self.data = data
        self.id = doc_id
        
    def get(self):
        return MockSnapshot(self.data)
        
    def set(self, data, merge=False):
        if merge:
            self.data.update(data)
        else:
            self.data = data
        print(f"MockDB: Set document {self.id}: {self.data}")

class MockSnapshot:
    def __init__(self, data):
        self.exists = bool(data)
        self._data = data
        
    def to_dict(self):
        return self._data

def get_or_create_user(user_data: dict):
    """
    Checks if user exists in DB. If not, creates them.
    Specific logic for 'demo@test.com' to ensure they have the specific 'bad data'.
    """
    global db
    if not db:
        print("DB not initialized. Skipping DB write.")
        return user_data

    email = user_data.get("email")
    uid = user_data.get("uid")
    
    # 1. Check if user exists
    users_ref = db.collection("users")
    user_doc = users_ref.document(uid).get()
    
    if user_doc.exists:
        print(f"User {email} found in DB.")
        return user_doc.to_dict()
    
    # 2. If new user, create them
    print(f"Creating new user: {email}")
    new_user_data = {
        "uid": uid,
        "email": email,
        "displayName": user_data.get("displayName", ""),
        "photoURL": user_data.get("photoURL", ""),
        "createdAt": firestore.SERVER_TIMESTAMP if hasattr(firestore, "SERVER_TIMESTAMP") else "TIMESTAMP",
        "mastery_score": 0,
        "weaknesses": []
    }

    # 3. CRITICAL: Inject BAD DATA for the Demo User if it's them
    if email == "demo@test.com":
        print("⚠️ DETECTED DEMO USER: Injecting weakness data.")
        new_user_data.update({
            "mastery_score": 65,
            "streak": 12,
            "weaknesses": ["Sliding Window", "Two Pointers"],
            "history": [
                {"problem": "Longest Substring", "status": "FAILED", "date": "2023-10-25"}
            ]
        })

    users_ref.document(uid).set(new_user_data)
    return new_user_data
