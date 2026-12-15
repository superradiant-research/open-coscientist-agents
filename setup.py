from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="open-coscientist-agents",
    version="0.0.1",
    author="conradry",
    author_email="",  # Add your email if you want to include it
    description="Implementation of multi-agent system for AI co-scientist",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/superradiant-research/open-coscientist-agents",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.12",
    package_data={"coscientist": ["prompts/*.md", "researcher_config.json"]},
    install_requires=[
        "jinja2>=3.1.2",
        "gpt-researcher==0.17.0",
        "langchain-mcp-adapters>=0.3.2,<1",
        "langgraph>=1.3.3,<2",
        "langchain-core>=1.9.5,<2",
        "langchain-openai>=1.8.10,<2",
        "langchain-anthropic>=1.9.1,<2",
        "langchain-google-genai>=4.6,<5",
        "networkx>=3.5",
        "scikit-learn>=1.7.0",
        "numpy>=1.26",
        "pydantic>=2,<3",
        "typing-extensions>=4.5.0",
    ],
    extras_require={
        "viewer": ["portalocker>=3.1", "streamlit>=1.46.1", "st-cytoscape>=0.0.5", "pandas>=2"],
        "notebook": ["ipython>=8.0.0"],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.0.0",
            "mypy>=1.0.0",
            "ruff>=0.0.1",
            "pre-commit>=3.0.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.0.0",
        ],
    },
)
