import uvicorn
from dotenv import load_dotenv
import os

load_dotenv()

if __name__ == "__main__":
    print("[*] Starting Agent Monitor API...")
    uvicorn.run(
        "app.main:app",
        host=os.getenv("IP_ADDRESS"),
        port=int(os.getenv("PORT")),
        reload=True
    )