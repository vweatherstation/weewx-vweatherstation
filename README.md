# weewx-vweatherstation

A [WeeWX](https://weewx.com) extension that uploads your weather station's
readings to [VWeatherStation](https://vweatherstation.com), where you get a
free live station page, history graphs, data export and optional email alerts.

It runs **alongside** WeeWX's built-in Weather Underground uploader, so you
can keep posting to Weather Underground and post to VWeatherStation as well.

Works with WeeWX 4.6 or later and WeeWX 5.x (Python 3).

Setup guide: <https://vweatherstation.com/pws/weewx/>

## 1. Get a Station ID and Key

Register your station (free, no account or password) at
<https://vweatherstation.com/pws/connect/>. The next screen shows your
**Station ID** and **Station Key**. They are also on your station's private
management page.

## 2. Install the extension

WeeWX 5:

```
weectl extension install https://pws.vweatherstation.com/downloads/weewx-vweatherstation.zip
```

WeeWX 4:

```
wget https://pws.vweatherstation.com/downloads/weewx-vweatherstation.zip
sudo wee_extension --install weewx-vweatherstation.zip
```

If WeeWX was installed from a DEB or RPM package, put `sudo` in front of the
`weectl` command.

## 3. Add your ID and Key

Open `weewx.conf` (`/etc/weewx/weewx.conf` for package installs,
`~/weewx-data/weewx.conf` for pip installs). The installer added this section
under `[StdRESTful]`:

```
    [[VWeatherStation]]
        enable = true
        station = replace_me
        password = replace_me
```

Replace the two `replace_me` values with your Station ID and Station Key:

```
    [[VWeatherStation]]
        enable = true
        station = a1b2c3d4e5f6
        password = 0123456789abcdef0123
```

## 4. Restart WeeWX

```
sudo systemctl restart weewx
```

Within one archive interval (usually 5 minutes) your log will show:

```
VWeatherStation: Published record 2026-12-16 10:05:00 UTC
```

and your station page at vweatherstation.com goes live.

## Options

All options go in the `[[VWeatherStation]]` section.

| Option | Default | What it does |
|---|---|---|
| `enable` | `true` | Set to `false` to pause uploads without uninstalling. |
| `station` | (required) | Your VWeatherStation Station ID. |
| `password` | (required) | Your VWeatherStation Station Key. |
| `post_indoor_observations` | `true` | Send indoor temperature and humidity. |
| `post_interval` | archive interval | Minimum seconds between uploads. |
| `server_url` | `https://pws.vweatherstation.com/pws/upload.php` | Only change this if asked to. |
| `log_success` / `log_failure` | WeeWX default | Log each upload, or each failure. |

## Troubleshooting

* **`VWeatherStation: Bad login; waiting 60.0 minutes then retrying`**: the
  Station ID or Key is wrong. Copy them again from your management page,
  then restart WeeWX.
* **No `VWeatherStation` lines in the log at all**: check that
  `user.vweatherstation.VWeatherStation` is listed in `restful_services`
  under `[Engine] [[Services]]`, and that `station`/`password` are not still
  `replace_me`.
* **`Posting not enabled`**: set `enable = true`.

Your management page at vweatherstation.com has a live "Connection
diagnostics" panel that shows every upload attempt and why any was refused.

## Uninstall

```
weectl extension uninstall vweatherstation
```

## Licence

GPLv3, the same as WeeWX. See `LICENSE.txt`.
