#!/usr/bin/env python3
"""LAMIS command-line entry point."""

import argparse
import asyncio


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the LAMIS embodied AI runtime.")
    parser.add_argument(
        "--mode",
        choices=("conversational",),
        default="conversational",
        help="Runtime mode. Only conversational mode is currently wired to this entry point.",
    )
    args = parser.parse_args()

    if args.mode == "conversational":
        from realtime_multimodal import main as run_conversational

        asyncio.run(run_conversational())


if __name__ == "__main__":
    main()
