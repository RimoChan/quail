from setuptools import setup

with open('README.md', encoding='utf-8') as f:
    readme = f.read()

setup(
    name='quail',
    version='1.0.1',
    description='鹌鹑！',
    long_description=readme,
    long_description_content_type='text/markdown',
    packages=['quail'],
    python_requires='>=3.8',
    install_requires=[
        'fire>=0.7.0',
        'pywin32>=308',
        'winotify>=1.1.0',
        'PyYAML>=6.0',
    ],
)
