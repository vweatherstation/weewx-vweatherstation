# Copyright 2026 VWeatherStation
# Distributed under the terms of the GNU General Public License (GPLv3),
# the same licence as WeeWX itself.
"""
WeeWX uploader for VWeatherStation (https://vweatherstation.com).

Sends each archive record to your VWeatherStation station page. It runs
alongside the built-in Weather Underground uploader, so you can post to both.

Installation:
    weectl extension install https://pws.vweatherstation.com/downloads/weewx-vweatherstation.zip

Then edit weewx.conf:

[StdRESTful]
    [[VWeatherStation]]
        enable = true
        station = YOUR_STATION_ID
        password = YOUR_STATION_KEY

Your Station ID and Key are on your station's management page at
vweatherstation.com. Restart WeeWX after editing.
"""

import logging
import queue
import urllib.error

import weewx
import weewx.manager
import weewx.restx
from weewx.restx import StdRESTful, AmbientThread, BadLogin

log = logging.getLogger(__name__)

VERSION = "1.0.0"

DEFAULT_URL = "https://pws.vweatherstation.com/pws/upload.php"


class VWeatherStationThread(AmbientThread):
    """Weather Underground style upload, pointed at VWeatherStation.

    The only difference from the stock Ambient thread is that a refused
    station ID or key (HTTP 401) is treated as a bad login, so WeeWX stops
    hammering the server and logs a clear message instead of retrying."""

    def handle_exception(self, e, count):
        if isinstance(e, urllib.error.HTTPError) and e.code == 401:
            raise BadLogin("VWeatherStation refused the station ID or key "
                           "(check 'station' and 'password' in [[VWeatherStation]])")
        super().handle_exception(e, count)


class VWeatherStation(StdRESTful):
    """WeeWX service that posts archive records to VWeatherStation."""

    def __init__(self, engine, config_dict):
        super().__init__(engine, config_dict)

        site_dict = weewx.restx.get_site_dict(
            config_dict, 'VWeatherStation', 'station', 'password')
        if site_dict is None:
            return

        site_dict.setdefault('server_url', DEFAULT_URL)
        # Indoor readings are shown on the station page if sent.
        site_dict.setdefault('post_indoor_observations', True)
        site_dict['softwaretype'] = "weewx-%s/vws-%s" % (weewx.__version__, VERSION)

        # Options that only make sense for the stock WU uploader.
        for opt in ('rapidfire', 'rtfreq', 'archive_post', 'api_key'):
            site_dict.pop(opt, None)

        manager_dict = weewx.manager.get_manager_dict_from_config(
            config_dict, 'wx_binding')

        self.archive_queue = queue.Queue()
        self.archive_thread = VWeatherStationThread(
            self.archive_queue,
            manager_dict,
            protocol_name="VWeatherStation",
            **site_dict)
        self.archive_thread.start()
        self.bind(weewx.NEW_ARCHIVE_RECORD, self.new_archive_record)
        log.info("VWeatherStation: version %s, data for station %s will be posted",
                 VERSION, site_dict['station'])

    def new_archive_record(self, event):
        self.archive_queue.put(event.record)
