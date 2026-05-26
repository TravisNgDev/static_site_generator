from textnode import TextNode, TextType
from htmlnode import LeafNode, HTMLNode, ParentNode
from markdown_parser import generate_page, generate_pages_recursive

import os
import sys
import shutil


def copy_static_to_public(static_dir, public_dir):
    if not os.path.exists(public_dir):
        os.makedirs(public_dir)
    else:
        shutil.rmtree(public_dir)
        os.makedirs(public_dir)

    for item in os.listdir(static_dir):
        src_path = os.path.join(static_dir, item)
        dest_path = os.path.join(public_dir, item)
        if os.path.isfile(src_path):
            shutil.copy(src_path, dest_path)
        elif os.path.isdir(src_path):
            copy_static_to_public(src_path, dest_path)


def main():
    base_path = sys.argv[1] if len(sys.argv) > 1 else "/"
    copy_static_to_public("static", "public")
    generate_pages_recursive("content", "template.html", "docs", base_path)

if __name__ == "__main__":
    main()
