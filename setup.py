"""Setup configuration for GMIP package."""

from setuptools import setup, find_packages

setup(
    name="gmip",
    version="2.0.0",
    description="Genetic Mutation Intelligence Platform - Pharma-grade AI for genomic analysis",
    author="Computational Biology Team",
    author_email="info@gmip.io",
    url="https://github.com/your-org/gmip",
    packages=find_packages(exclude=["tests", "docs"]),
    python_requires=">=3.10",
    install_requires=[
        "torch==2.0.1",
        "numpy==1.24.3",
        "pandas==2.0.3",
        "scikit-learn==1.3.0",
        "scipy==1.11.2",
        "networkx==3.1",
        "pydantic==2.1.1",
        "fastapi==0.103.0",
        "uvicorn==0.23.2",
        "streamlit==1.27.0",
        "requests==2.31.0",
        "python-dotenv==1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "gmip=gmip.__main__:test_system",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
    ],
)
