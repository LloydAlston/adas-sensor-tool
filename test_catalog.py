TEST_CATALOG = [
    {
        "id": "AEB-001",
        "function": "AEB",
        "description": "Emergency braking — stationary vehicle ahead",
        "sensors": ["camera", "radar", "lidar"],
        "weather": "clear",
        "ego_speed_kph": 50,
        "pass_criteria": {
            "max_ttc_s": 2.5,
            "min_decel_ms2": 6.0,
        },
        "priority": "P1"
    },
    {
        "id": "AEB-002",
        "function": "AEB",
        "description": "Emergency braking — pedestrian crossing",
        "sensors": ["camera", "radar"],
        "weather": "clear",
        "ego_speed_kph": 40,
        "pass_criteria": {
            "max_ttc_s": 2.0,
            "min_decel_ms2": 7.0,
        },
        "priority": "P1"
    },
    {
        "id": "AEB-003",
        "function": "AEB",
        "description": "Emergency braking — heavy rain",
        "sensors": ["camera", "radar", "lidar"],
        "weather": "heavy_rain",
        "ego_speed_kph": 50,
        "pass_criteria": {
            "max_ttc_s": 3.0,
            "min_decel_ms2": 5.0,
        },
        "priority": "P1"
    },
    {
        "id": "ACC-001",
        "function": "ACC",
        "description": "Adaptive cruise — vehicle following",
        "sensors": ["radar", "camera"],
        "weather": "clear",
        "ego_speed_kph": 120,
        "pass_criteria": {
            "max_headway_s": 1.8,
            "max_speed_error_kph": 2.0,
        },
        "priority": "P2"
    },
    {
        "id": "ACC-002",
        "function": "ACC",
        "description": "Adaptive cruise — cut-in vehicle",
        "sensors": ["radar", "camera", "lidar"],
        "weather": "clear",
        "ego_speed_kph": 130,
        "pass_criteria": {
            "max_reaction_s": 0.5,
            "min_decel_ms2": 3.5,
        },
        "priority": "P2"
    },
    {
        "id": "LKA-001",
        "function": "LKA",
        "description": "Lane keeping — solid white markings",
        "sensors": ["camera"],
        "weather": "clear",
        "ego_speed_kph": 100,
        "pass_criteria": {
            "max_lateral_dev_m": 0.2,
            "min_confidence": 0.75,
        },
        "priority": "P2"
    },
    {
        "id": "LKA-002",
        "function": "LKA",
        "description": "Lane keeping — faded markings in rain",
        "sensors": ["camera"],
        "weather": "rain",
        "ego_speed_kph": 90,
        "pass_criteria": {
            "max_lateral_dev_m": 0.35,
            "min_confidence": 0.55,
        },
        "priority": "P2"
    },
    {
        "id": "BSD-001",
        "function": "BSD",
        "description": "Blind spot — vehicle at motorway speed",
        "sensors": ["radar", "camera"],
        "weather": "clear",
        "ego_speed_kph": 120,
        "pass_criteria": {
            "min_detection_range_m": 8.0,
            "max_false_positive_rate": 0.02,
        },
        "priority": "P2"
    },
    {
        "id": "TSR-001",
        "function": "TSR",
        "description": "Speed sign recognition — urban",
        "sensors": ["camera"],
        "weather": "clear",
        "ego_speed_kph": 50,
        "pass_criteria": {
            "min_recognition_distance_m": 60.0,
            "min_accuracy_pct": 95.0,
        },
        "priority": "P3"
    },
]
