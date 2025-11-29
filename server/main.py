import argparse
import os
import sys
from dotenv import load_dotenv

# -----------------------------------------------------
# FORCE LOAD .env FROM PROJECT ROOT
# -----------------------------------------------------
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV_PATH = os.path.join(ROOT_DIR, ".env")
print("Loading .env from:", ENV_PATH)
load_dotenv(ENV_PATH)
# -----------------------------------------------------

# Ensure server folder is accessible
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from server.pipeline import run_pipeline
