from setuptools import setup, find_packages

setup(
    name="ironcore",
    version="0.1.0",
    description="Sistema inteligente de análise de dados e gestão de projetos com IA",
    author="Seu Nome",
    author_email="seu@email.com",
    packages=find_packages(),
    install_requires=[
        line.strip()
        for line in open("requirements.txt").readlines()
        if line.strip() and not line.startswith("#")
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "ironcore=api.main:main",
        ],
    },
)
