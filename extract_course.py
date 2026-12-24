#!/usr/bin/env python3
"""
Script to extract Educative course content via headless Chrome
"""
import json
import subprocess
import time
import os

def run_js_command(js_code):
    """Execute JavaScript in Chrome and return result"""
    result = subprocess.run(
        ["node", "-e", f"console.log({js_code})"],
        capture_output=True,
        text=True
    )
    return result.stdout.strip()

def extract_lesson_content():
    """Extract content from current lesson using JavaScript injection"""
    js_code = """
    (function() {
        const content = document.querySelector('[role="main"]') || 
                       document.querySelector('.content') ||
                       document.querySelector('main') ||
                       document.body;
        return content.innerText;
    })()
    """
    return js_code

print("Script ready for content extraction")
