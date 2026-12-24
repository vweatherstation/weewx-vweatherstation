# Installer for the VWeatherStation uploader (WeeWX 4.x and 5.x).
from weecfg.extension import ExtensionInstaller


def loader():
    return VWeatherStationInstaller()


class VWeatherStationInstaller(ExtensionInstaller):
    def __init__(self):
        super().__init__(
            version="1.0.0",
            name='vweatherstation',
            description='Upload weather data to VWeatherStation (vweatherstation.com).',
            author="VWeatherStation",
            author_email="",
            restful_services='user.vweatherstation.VWeatherStation',
            config={
                'StdRESTful': {
                    'VWeatherStation': {
                        'enable': 'true',
                        'station': 'replace_me',
                        'password': 'replace_me',
                    }
                }
            },
            files=[('bin/user', ['bin/user/vweatherstation.py'])]
        )
