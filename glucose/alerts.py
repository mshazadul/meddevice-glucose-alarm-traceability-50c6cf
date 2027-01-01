"""How each kind of alert is presented. A low and a dead sensor must not sound alike."""

PRESENTATION = {
    "LOW": {
        "priority": "urgent",
        "tone": "three long tones, repeated every minute until acknowledged",
        "message": "LOW GLUCOSE",
    },
    "SENSOR_FAULT": {
        "priority": "advisory",
        "tone": "two short tones, once",
        "message": "SENSOR SIGNAL LOST - glucose unknown",
    },
}


def present(alert):
    return PRESENTATION[alert.kind]
