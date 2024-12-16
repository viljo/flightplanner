import os
import sys

PROJECT_PATH = os.getcwd()
SOURCE_PATH = os.path.join(PROJECT_PATH, "..")
sys.path.append(SOURCE_PATH)


def Stripped(str: str):
    return str.replace(" ", "").replace("\n", "").replace("\t","")
