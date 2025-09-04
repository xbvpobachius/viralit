#!/usr/bin/env python3
"""
Main module for uploader package, providing command-line interface
"""
import sys
import argparse
import os
from .upload import upload_reel

def main():
    """
    Command-line entry point for the uploader
    """
    parser = argparse.ArgumentParser(description="Instagram Reels Uploader")
    parser.add_argument("-v", "--video", required=True, help="Path to video file to upload")
    parser.add_argument("-c", "--caption", default="#reels", help="Caption for the video")
    parser.add_argument("-d", "--debug", action="store_true", help="Enable debug mode")
    parser.add_argument("--user", default=os.getenv("INSTAGRAM_USERNAME"), help="Instagram username")
    parser.add_argument("--passw", default=os.getenv("INSTAGRAM_PASSWORD"), help="Instagram password")

    args = parser.parse_args()

    if not args.user or not args.passw:
        print("❌ Missing Instagram credentials. Use --user/--passw or set environment variables.")
        sys.exit(1)

    # Upload the video
    try:
        upload_result = upload_reel(
            args.video,
            args.caption,
            username=args.user,
            password=args.passw,
            debug=args.debug,
        )
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        sys.exit(1)

    if upload_result:
        print(f"✅ Upload successful! Media ID: {upload_result}")
    else:
        print("❌ Upload failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
