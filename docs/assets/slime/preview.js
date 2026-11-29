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
      "columns": 4,
      "cell": [
        64,
        64
      ],
      "anchor": [
        32,
        57
      ],
      "fps": 3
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
        68,
        68
      ],
      "anchor": [
        34,
        59
      ],
      "fps": 6,
      "suggested_forward_per_frame_model_units": 1.05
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
      "durations_ms": [
        80,
        135,
        95,
        55,
        90,
        100,
        115,
        85
      ],
      "phase_names": [
        "rest",
        "compress",
        "coil",
        "spring",
        "ram",
        "recoil",
        "settle",
        "rest"
      ]
    }
  }
};
