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
      "fps": 7,
      "suggested_forward_per_frame_model_units": 1.311,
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
            0.3600000000000003,
            1.3054999999999999,
            -4.440892098500626e-16
          ]
        },
        {
          "after_frame": 4,
          "support": "R",
          "root_delta_xyz": [
            -0.3600000000000003,
            1.3054999999999999,
            -4.440892098500626e-16
          ]
        }
      ]
    },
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
      "fps": 8,
      "durations_ms": [
        90,
        125,
        165,
        65,
        95,
        120,
        140,
        80
      ],
      "phase_names": [
        "guard",
        "load",
        "draw back",
        "step",
        "impact",
        "follow through",
        "withdraw",
        "guard"
      ]
    }
  }
};
