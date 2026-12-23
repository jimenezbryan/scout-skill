"""Fictional export interface. Writing a file is outside this example."""
import argparse

def parser():
    command = argparse.ArgumentParser()
    command.add_argument("--format", choices=["json", "csv"], default="json")
    command.add_argument("--output", required=True)
    return command

if __name__ == "__main__":
    print(parser().parse_args())
