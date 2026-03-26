#!/usr/bin/env python3
"""
iOS Automation Framework Setup
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip()
        for line in requirements_file.read_text().split('\n')
        if line.strip() and not line.startswith('#')
    ]

setup(
    name="ios-automation-framework",
    version="1.0.0",
    author="iOS Automation Team",
    author_email="automation@example.com",
    description="A comprehensive iOS automation framework for iPhone/iPad",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourorg/ios-automation-framework",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: MacOS",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'ios-cli=cli.ios_cli:cli',
        ],
    },
    include_package_data=True,
    package_data={
        '': ['*.yaml', '*.yml', '*.json'],
    },
    extras_require={
        'dev': [
            'pytest>=7.4.3',
            'pytest-timeout>=2.2.0',
            'black>=23.12.0',
            'flake8>=6.1.0',
            'mypy>=1.7.1',
        ],
    },
    project_urls={
        'Bug Reports': 'https://github.com/yourorg/ios-automation-framework/issues',
        'Source': 'https://github.com/yourorg/ios-automation-framework',
        'Documentation': 'https://github.com/yourorg/ios-automation-framework/wiki',
    },
)
