from setuptools import setup

setup(
    name='DesertPeakRally',
    version='1.0.0',
    options={
        'build_apps': {
            'application_id': 'org.example.desertrally',
            'android_version_code': 1,
            'platforms': ['android_arm64'],  # most current phones
            'gui_apps': {'desert_rally': 'main.py'},
            'plugins': ['pandagles'],
            'extra_prc_data': 'load-display pandagles\n',
        },
    },
    classifiers=['Topic :: Games/Entertainment'],
)
