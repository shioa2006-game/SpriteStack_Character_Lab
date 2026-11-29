"use strict";
window.spriteStackLayouts ??= {};
window.spriteStackLayouts[new URL(".", document.currentScript.src).href] = {
  "camera": {
    "pitch_deg": 24,
    "pixels_per_unit": 1.5,
    "base_pivot": [
      32,
      57
    ]
  },
  "clips": {
    "breathe": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 5,
      "cell": [
        64,
        64
      ],
      "anchor": [
        32,
        57
      ],
      "fps": 5
    },
    "walk": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 6,
      "cell": [
        64,
        64
      ],
      "anchor": [
        32,
        57
      ],
      "fps": 8,
      "suggested_forward_per_frame_model_units": 2.2
    },
    "attack": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 8,
      "cell": [
        80,
        80
      ],
      "anchor": [
        40,
        65
      ],
      "fps": 10,
      "durations_ms": [
        65,
        100,
        85,
        55,
        80,
        85,
        115,
        85
      ],
      "phase_names": [
        "hover",
        "rise",
        "gather",
        "dive",
        "bite",
        "brake",
        "climb",
        "hover"
      ]
    }
  }
};
