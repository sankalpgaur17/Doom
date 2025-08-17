import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s]: %(message)s')
 
list_of_files = [
    "DOOM/backend/requirements.txt",
    "DOOM/backend/.env.example",
    "DOOM/backend/main.py",
    "DOOM/backend/utils/cleaning.py",
    "DOOM/backend/utils/eda.py",
    "DOOM/backend/utils/charts.py",
    "DOOM/backend/utils/kpis.py",
    "DOOM/backend/utils/pinecone_client.py",
    "DOOM/backend/groq_client.py",
    "DOOM/frontend/package.json",
    "DOOM/frontend/vite.config.js",
    "DOOM/frontend/tailwind.config.js",
    "DOOM/frontend/postcss.config.js",
    "DOOM/frontend/index.html",
    "DOOM/frontend/src/main.jsx",
    "DOOM/frontend/src/App.jsx",
    "DOOM/frontend/src/index.css",
    "DOOM/frontend/src/components/UploadPanel.jsx",
    "DOOM/frontend/src/components/KPICards.jsx",
    "DOOM/frontend/src/components/FilterPanel.jsx",
    "DOOM/frontend/src/components/ChartsGrid.jsx",
    "DOOM/frontend/src/components/Chatbot.jsx",
    "DOOM/frontend/src/services/api.js",
    "DOOM/README.md"
]


for filepath in list_of_files:
    file_path = Path(filepath)
    filedir, filename = os.path.split(file_path)


    if filedir !="":
        os.makedirs(filedir, exist_ok=True)
        logging.info(f"Creating directory: {filedir} for the file:{filename}")

    if (not os.path.exists(filepath)) or (os.path.getsize(filepath) == 0):
        with open(filepath, "w") as f:
            pass
            logging.info(f"Creating empty file: {filepath}")


    else:
        logging.info(f"{filepath} already exists")