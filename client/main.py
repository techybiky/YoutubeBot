# client/main.py
# client/main.py
import os
import sys

# Ensure the project root is always in Python path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

import argparse
from server.pipeline import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="AI / Manual Video Pipeline")

    parser.add_argument("--topic", help="Topic for AI-generated script")
    parser.add_argument("--manual-script", help="Path to manual script.txt")
    parser.add_argument("--manual-images", help="Folder containing manual images")
    parser.add_argument("--length", type=int, default=60, help="Approx video length")
    parser.add_argument("--upload", action="store_true", help="Auto upload to YouTube")
    parser.add_argument("--title", default=None, help="Custom YouTube title")

    args = parser.parse_args()

    result = run_pipeline(
        topic=args.topic,
        approx_seconds=args.length,
        upload=args.upload,
        manual_script=args.manual_script,
        manual_images_folder=args.manual_images,
        youtube_title=args.title
    )

    print("\n✔ Pipeline Completed:")
    print(result)

if __name__ == "__main__":
    main()
