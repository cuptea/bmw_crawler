#!/usr/bin/env python3
"""
Convenience script to run the Scrapy spider
"""

import sys
import os
from scrapy.cmdline import execute

if __name__ == '__main__':
    # Add project directory to path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Parse command line arguments
    args = sys.argv[1:]
    
    # Build scrapy command
    scrapy_args = ['scrapy', 'crawl', 'bmw_articles'] + args
    
    execute(scrapy_args)
