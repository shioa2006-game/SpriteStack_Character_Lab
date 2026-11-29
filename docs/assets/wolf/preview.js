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
      "fps": 3.5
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
      "fps": 10,
      "suggested_forward_per_frame_model_units": 1.85,
      "stance": {
        "L": [
          0,
          1,
          2,
          3
        ],
        "R": [
          3,
          4,
          5,
          0
        ]
      },
      "stopping_poses": [
        {
          "after_frame": 1,
          "support": "L",
          "root_delta_xyz": [
            0.0,
            0.9249999999999998,
            0.0
          ]
        },
        {
          "after_frame": 4,
          "support": "R",
          "root_delta_xyz": [
            0.0,
            0.9249999999999998,
            0.0
          ]
        }
      ]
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
        75,
        105,
        95,
        55,
        75,
        80,
        115,
        75
      ],
      "phase_names": [
        "watch",
        "brace",
        "load",
        "spring",
        "bite",
        "land",
        "settle",
        "watch"
      ]
    }
  }
};
