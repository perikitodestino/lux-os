"""Join the saved Wi-Fi network during startup without waiting for DHCP."""

try:
    import network
    import wifi_config

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(wifi_config.SSID, wifi_config.PASSWORD)
except (ImportError, AttributeError, OSError, ValueError):
    print("Lux Wi-Fi: startup connection unavailable")
